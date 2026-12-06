# core/single_instance.py

import hashlib
import json
import os
import time
from pathlib import Path

from PyQt6.QtCore import QLockFile, QObject, pyqtSignal
from PyQt6.QtNetwork import QLocalServer, QLocalSocket

from utils.helpers import get_cache_dir, log_line

SOCKET_TIMEOUT_MS = 300
WRITE_TIMEOUT_MS = 3000
FORWARD_BUDGET_MS = 4000
FORWARD_POLL_MS = 200
LOCK_STALE_MS = 30000

_instance_lock = None


def _user_digest() -> str:
    user = os.environ.get("USERNAME") or os.environ.get("USER") or ""
    return hashlib.sha1(user.encode("utf-8")).hexdigest()[:12]


def _server_name() -> str:
    return f"MusicPlayer-LocalPlayer-{_user_digest()}"


def _main_server_name() -> str:
    return f"MusicPlayer-Main-{_user_digest()}"


def acquire_instance_lock() -> bool:
    global _instance_lock

    lock = QLockFile(
        str(get_cache_dir() / f"player_instance_{_user_digest()}.lock")
    )
    lock.setStaleLockTime(LOCK_STALE_MS)

    if not lock.tryLock(0):
        return False

    _instance_lock = lock
    return True


def release_instance_lock():
    global _instance_lock

    if _instance_lock is not None:
        _instance_lock.unlock()
        _instance_lock = None


def _encode(payload: dict) -> bytes:
    return json.dumps(payload, ensure_ascii=False).encode("utf-8") + b"\n"


def _send_once(payload: dict, name: str = None) -> bool:
    socket = QLocalSocket()
    socket.connectToServer(name or _server_name())
    if not socket.waitForConnected(SOCKET_TIMEOUT_MS):
        socket.abort()
        return False

    socket.write(_encode(payload))
    socket.flush()

    deadline = time.monotonic() + WRITE_TIMEOUT_MS / 1000.0
    while socket.bytesToWrite() > 0 and time.monotonic() < deadline:
        if not socket.waitForBytesWritten(WRITE_TIMEOUT_MS):
            break

    delivered = socket.bytesToWrite() == 0
    socket.disconnectFromServer()
    socket.close()
    return delivered


def send_to_running_instance(payload: dict) -> bool:
    return _send_once(payload)


def send_to_main_window(payload: dict, budget_ms: int = FORWARD_BUDGET_MS) -> bool:
    """Send a payload to the main window, waiting briefly for its server.

    Returns True once the message has been handed to the main window.
    """
    deadline = time.monotonic() + budget_ms / 1000.0

    while True:
        if _send_once(payload, _main_server_name()):
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(FORWARD_POLL_MS / 1000.0)


def forward_with_retry(payload: dict, budget_ms: int = FORWARD_BUDGET_MS) -> bool:
    deadline = time.monotonic() + budget_ms / 1000.0

    while True:
        if _send_once(payload):
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(FORWARD_POLL_MS / 1000.0)


def _is_server_alive(name: str) -> bool:
    probe = QLocalSocket()
    probe.connectToServer(name)
    alive = probe.waitForConnected(SOCKET_TIMEOUT_MS)
    if alive:
        probe.disconnectFromServer()
    probe.abort()
    probe.close()
    return alive


def write_handoff_tracks(tracks: list) -> str:
    path = get_cache_dir() / (
        f"player_handoff_{os.getpid()}_{int(time.time() * 1000)}.json"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(tracks, ensure_ascii=False), encoding="utf-8")
    return str(path)


def read_handoff_tracks(path: str) -> list:
    if not path:
        return []
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as exc:
        log_line(f"[Player] failed to read handoff tracks: {exc}")
        return []

    return data if isinstance(data, list) else []


def delete_handoff_file(path: str):
    if not path:
        return
    try:
        Path(path).unlink()
    except Exception:
        pass


class _InstanceServer(QObject):
    message_received = pyqtSignal(dict)

    _label = "Instance"

    def _name(self) -> str:
        raise NotImplementedError

    def __init__(self, parent=None):
        super().__init__(parent)
        self._server = QLocalServer(self)
        self._buffers = {}
        self._server.newConnection.connect(self._on_new_connection)

    def listen(self) -> bool:
        name = self._name()

        if self._server.listen(name):
            return True

        error = self._server.errorString()
        self._server.close()

        if _is_server_alive(name):
            return False

        QLocalServer.removeServer(name)
        if self._server.listen(name):
            log_line(f"[{self._label}] removed stale local server")
            return True

        log_line(f"[{self._label}] local server listen failed: {error}")
        return False

    def close(self):
        try:
            self._server.close()
        except Exception:
            pass

    def _on_new_connection(self):
        while self._server.hasPendingConnections():
            socket = self._server.nextPendingConnection()
            if socket is None:
                continue
            self._buffers[socket] = b""
            socket.readyRead.connect(lambda s=socket: self._consume(s))
            socket.disconnected.connect(lambda s=socket: self._on_disconnected(s))

    def _consume(self, socket):
        if socket not in self._buffers:
            return

        buffer = self._buffers[socket] + bytes(socket.readAll())
        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            if line.strip():
                self._dispatch(line)
        self._buffers[socket] = buffer

    def _on_disconnected(self, socket):
        self._consume(socket)
        leftover = self._buffers.pop(socket, b"")
        if leftover.strip():
            self._dispatch(leftover)
        socket.deleteLater()

    def _dispatch(self, raw: bytes):
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            log_line(f"[{self._label}] invalid instance message: {exc}")
            return

        if isinstance(payload, dict):
            self.message_received.emit(payload)


class LocalPlayerServer(_InstanceServer):
    """Receives hand-offs addressed to the standalone player window."""

    _label = "Player"

    def _name(self) -> str:
        return _server_name()


class MainWindowServer(_InstanceServer):
    """Receives requests sent by the player back to the main window."""

    _label = "Main"

    def _name(self) -> str:
        return _main_server_name()
