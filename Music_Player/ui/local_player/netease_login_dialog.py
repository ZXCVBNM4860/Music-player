# ui/netease_login_dialog.py

import requests
from PyQt6.QtCore import Qt, QTimer, QUrl
from PyQt6.QtNetwork import QNetworkCookie
from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (
    QVBoxLayout,
    QDialog,QHBoxLayout,QLabel,
    QLineEdit,QMessageBox,QPushButton
)

from language import i18n
from ui.workers import run_async


NETEASE_LOGIN_URL = "https://music.163.com/#/login"


class PopupWebEnginePage(QWebEnginePage):
    def createWindow(self, window_type):
        return self


class NeteaseLoginDialog(QDialog):
    def __init__(self, parent=None, api_url="http://localhost:3000"):
        super().__init__(parent)

        self.setWindowTitle(i18n.tr("netease_login_title"))
        self.setMinimumSize(900, 650)

        self.api_url = api_url.rstrip("/")
        self.session = requests.Session()
        self.cookies = None
        self.user_info = None
        self._logged_in = False
        self._cookie_cache = {}

        self._build_ui()
        self._setup_cookie_monitor()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        tip = QLabel(i18n.tr("netease_login_web_tip"))
        tip.setObjectName("neteaseLoginTip")
        tip.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(tip)

        self.web_view = QWebEngineView()
        self._custom_page = PopupWebEnginePage(self.web_view)
        self.web_view.setPage(self._custom_page)

        settings = self.web_view.settings()
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, True
        )

        self.web_view.setUrl(QUrl(NETEASE_LOGIN_URL))
        layout.addWidget(self.web_view, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(10, 8, 10, 8)

        self.btn_manual = QPushButton(i18n.tr("netease_login_manual"))
        self.btn_manual.clicked.connect(self._show_manual_input)
        btn_row.addWidget(self.btn_manual)

        btn_row.addStretch()

        self.btn_cancel = QPushButton(i18n.tr("cancel"))
        self.btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(self.btn_cancel)

        layout.addLayout(btn_row)

    def _setup_cookie_monitor(self):
        profile = self.web_view.page().profile()
        self._cookie_store = profile.cookieStore()
        self._cookie_store.cookieAdded.connect(self._on_cookie_added)

    def _on_cookie_added(self, cookie: QNetworkCookie):
        try:
            name = bytes(cookie.name()).decode("utf-8", errors="ignore")
            value = bytes(cookie.value()).decode("utf-8", errors="ignore")
        except Exception:
            return

        if not name or not value:
            return

        if name in ("MUSIC_U", "__csrf"):
            self._cookie_cache[name] = value

        if self._logged_in:
            return

        if "MUSIC_U" not in self._cookie_cache:
            return

        self._logged_in = True
        self.cookies = dict(self._cookie_cache)
        QTimer.singleShot(300, self._finalize_login)

    def _finalize_login(self):
        run_async(
            self._fetch_user_info,
            on_success=self._on_user_info_loaded,
            on_error=self._on_user_info_failed,
        )

    def _fetch_user_info(self):
        response = self.session.get(
            f"{self.api_url}/login/status",
            cookies=self.cookies,
            timeout=10,
        )
        profile = response.json().get("data", {}).get("profile") or {}
        return {
            "nickname": profile.get("nickname", ""),
            "userId": profile.get("userId", ""),
        }

    def _on_user_info_loaded(self, user_info):
        self.user_info = user_info
        self._finish_login()

    def _on_user_info_failed(self, message):
        self.user_info = {"nickname": "", "userId": ""}
        self._finish_login()

    def _finish_login(self):
        QMessageBox.information(self, i18n.tr("success_title"), i18n.tr("netease_login_ok"))
        self.accept()

    def _show_manual_input(self):
        dialog = _ManualCookieDialog(self)
        if dialog.exec():
            cookies = dialog.get_cookies()
            if cookies:
                self.cookies = cookies
                self._finalize_login()

    def get_cookies(self):
        return self.cookies

    def get_user_info(self):
        return self.user_info

    def closeEvent(self, event):
        try:
            self._cookie_store.cookieAdded.disconnect(self._on_cookie_added)
        except Exception:
            pass
        event.accept()


class _ManualCookieDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle(i18n.tr("netease_login_manual_title"))
        self.setMinimumSize(420, 220)

        self._cookies = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(i18n.tr("netease_login_cookie_tip")))

        self.music_u_input = QLineEdit()
        self.music_u_input.setPlaceholderText(i18n.tr("placeholder_music_u"))
        layout.addWidget(self.music_u_input)

        self.csrf_input = QLineEdit()
        self.csrf_input.setPlaceholderText(i18n.tr("placeholder_csrf"))
        layout.addWidget(self.csrf_input)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        btn_ok = QPushButton(i18n.tr("netease_login_btn"))
        btn_ok.clicked.connect(self._on_ok)
        btn_row.addWidget(btn_ok)

        btn_cancel = QPushButton(i18n.tr("cancel"))
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        layout.addLayout(btn_row)

    def _on_ok(self):
        music_u = self.music_u_input.text().strip()
        csrf = self.csrf_input.text().strip()

        if not music_u:
            QMessageBox.warning(
                self, i18n.tr("notice"), i18n.tr("netease_login_cookie_incomplete")
            )
            return

        self._cookies = {"MUSIC_U": music_u, "__csrf": csrf}
        self.accept()

    def get_cookies(self):
        return self._cookies