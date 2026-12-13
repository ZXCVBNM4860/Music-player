# Music Player

一个基于 PyQt6 + NeteaseCloudMusicApi Enhanced 的网易云音乐下载器与本地播放器。

A NetEase Cloud Music downloader and local player built with PyQt6 and NeteaseCloudMusicApi Enhanced.

本项目仅供学习交流使用，请勿用于商业用途。

This project is for educational and personal use only. Do not use it for commercial purposes.

当前版本 / Current version：`1.6.3`

## 功能 / Features

### 下载 / Download

- **搜索发现** — 搜索歌曲、歌单、MV
- **Search** — Search songs, playlists and MVs
- **歌单浏览** — 查看歌单完整曲目列表，单首试听或下载
- **Playlist browsing** — View full track list, preview or download individually
- **本地下载** — 单曲、歌单、MV 下载，可选 MP3（128k / 192k / 320k）或 FLAC
- **Local download** — Download songs, playlists and MVs in MP3 (128k / 192k / 320k) or FLAC
- **试听版检测** — 时长不超过 40 秒的文件自动移至 `rejected_trial/` 而非直接删除
- **Trial detection** — Files of 40s or less are moved to `rejected_trial/` instead of being deleted
- **断点重试** — 下载失败自动重试，最多 3 次
- **Retry** — Failed downloads retry automatically, up to 3 times
- **下载控制** — 支持暂停、继续与停止，实时显示进度、已下载大小与速度
- **Download control** — Pause, resume and stop, with live progress, size and speed

### 本地播放器 / Local Player

本地播放器是一个**独立进程**，可与主界面同时运行，通过 IPC 通信，不会重复多开。

The local player runs as a **separate process** alongside the main window, communicating over IPC and never duplicating itself.

- **本地曲库** — 扫描本地音乐文件夹，支持 MP3 / FLAC / WAV / M4A / OGG / AAC
- **Local library** — Scan music folders, supporting MP3 / FLAC / WAV / M4A / OGG / AAC
- **播放控制** — 播放 / 暂停 / 上一首 / 下一首 / 进度拖动 / 音量调节
- **Playback control** — Play / pause / prev / next / seek / volume
- **播放模式** — 顺序播放 / 随机播放 / 单曲循环
- **Playback modes** — Sequential / shuffle / repeat-one
- **随机种子** — 自定义随机种子，同一种子产生固定打乱顺序
- **Random seed** — Custom seed produces deterministic shuffle order
- **倍速播放** — 0.1x ~ 5.0x 连续可调
- **Playback speed** — Continuously adjustable from 0.1x to 5.0x
- **自动匹配本地** — 在线歌曲优先播放同名同歌手的本地文件，无需重复下载
- **Auto local match** — Prefer a matching local file over the online source
- **快速下载** — 可选开启；开启后打开歌单即在后台补齐本地缺失的歌曲，线程数可调（默认 5）
- **Fast download** — Opt-in; once enabled, missing tracks are cached in the background when a playlist opens (5 threads by default)
- **缓存上限** — 自定义缓存大小（默认 3 GB），退出时按大小清理最旧文件
- **Cache limit** — Custom cache size (3 GB by default), oldest files cleaned on exit
- **专辑封面** — 本地内嵌封面 + 网易云在线封面
- **Cover art** — Embedded cover + online cover from Netease
- **歌词** — 滚动歌词显示，支持桌面歌词（位置与字号可调）
- **Lyrics** — Scrolling lyrics with a desktop lyric overlay (position and font size configurable)
- **10 段均衡器** — 内置 7 种预设，实时生效
- **10-band equalizer** — 7 presets, applies in real time
- **播放列表** — 创建、重命名、删除、添加曲目
- **Playlists** — Create, rename, delete, add tracks
- **最近播放** — 自动记录，最多 500 条
- **Recently played** — Auto-tracked, up to 500 entries
- **系统媒体控制** — 支持 Windows 媒体控制中心（SMTC）与系统媒体键
- **System media control** — Windows SMTC and hardware media keys

### 网易云 / Netease Cloud Music

- **登录** — 内嵌浏览器加载官方登录页，自动捕获 Cookie，登录状态持久化
- **Login** — Embedded browser loads the official login page, cookies captured automatically and persisted
- **歌单管理** — 查看、创建、收藏歌单
- **Playlist management** — View, create and subscribe to playlists
- **收藏歌曲** — 一键收藏到指定歌单，多个歌单时弹窗选择
- **Favorite** — One-click favorite to a chosen playlist, prompt on multiple
- **每日推荐** — 一键加载当日推荐
- **Daily recommend** — Load daily recommendations in one click
- **私人雷达** — 一键加载私人雷达歌单
- **Private radar** — Load the personal radar playlist in one click
- **歌曲评论** — 查看热门与最新评论，支持发表评论、回复与点赞
- **Comments** — Browse hot and latest comments, post, reply and like
- **在线播放** — 网易云歌曲自动缓存到本地后播放
- **Online playback** — Netease tracks cached locally before playback
- **发送到播放器** — 将当前搜索结果的歌曲列表或选中的歌单送入播放器
- **Send to player** — Push the current result list or a selected playlist into the player

### 其他 / Misc

- **AI 助手** — 内置 DeepSeek 对话，支持 Markdown 渲染与推理过程展示
- **AI assistant** — Built-in DeepSeek chat with markdown rendering and reasoning display
- **多语言** — 实时切换中文 / English（各 429 条文案）
- **Multi-language** — Switch between Chinese / English in real time (429 keys each)
- **主题切换** — 暗色 / 亮色 / 跟随系统
- **Themes** — Dark / light / system
- **一键安装 API** — 内置安装向导，自动检测并配置 Node.js 环境、拉取 API 源码
- **One-click API installer** — Built-in wizard detects Node.js and pulls the API source

## 系统要求 / System Requirements

- **Windows 10 及以上**（推荐平台）/ **Windows 10+** (recommended)
- Python 3.9+
- [NeteaseCloudMusicApi Enhanced](https://github.com/xgxdmx/NeteaseMusic-API) 服务（可自行部署，或使用内置安装向导）
- [NeteaseCloudMusicApi Enhanced](https://github.com/xgxdmx/NeteaseMusic-API) service (self-hosted, or use the built-in installer)

> **关于跨平台 / About cross-platform**
>
> 部分代码按 Windows 设计，例如 `core/smtc_manager.py` 在模块顶层无条件 `import winreg`，`main.py`、`core/api_installer.py` 也直接调用 `ctypes.windll`。因此在 Linux / macOS 上无法直接运行，需要先做条件导入改造。
>
> Some modules are Windows-specific: `core/smtc_manager.py` imports `winreg` unconditionally at module top level, and `main.py` / `core/api_installer.py` call `ctypes.windll` directly. Running on Linux / macOS requires making these imports conditional first.

## 快速开始 / Quick Start

1. 部署 NeteaseCloudMusicApi Enhanced 服务，或使用程序内置的安装向导
2. 安装依赖：`pip install -r requirements.txt`
3. 运行 `python main.py`；或启动打包后的 `MusicPlayer.exe`
4. 在「API 服务器」一栏填写 API 地址（默认 `http://localhost:3000`）并点击「检测」
5. 开始搜索、下载；需要本地播放时点击进入播放器（独立进程，源码运行也可单独用 `python main.py --player` 启动，打包后对应 `MusicPlayer.exe --player`）

---

1. Deploy NeteaseCloudMusicApi Enhanced, or use the built-in installer
2. Install dependencies: `pip install -r requirements.txt`
3. Run `python main.py`, or launch the packaged `MusicPlayer.exe`
4. Fill in the API address (default `http://localhost:3000`) and click "Check"
5. Start searching or downloading; open the player when needed (a separate process, also startable via `python main.py --player` from source, or `MusicPlayer.exe --player` when packaged)

## 使用说明 / Usage Notes

- **播放器是独立进程** — 主界面与播放器各自持有窗口，通过 `QLocalServer` / `QLocalSocket` 传递以换行分隔的 JSON 消息。重复启动播放器会转发到已有实例，而不是新开一个窗口。
- **Player is a separate process** — The main window and player each own their window and exchange newline-delimited JSON over `QLocalServer` / `QLocalSocket`. Launching the player again forwards to the existing instance instead of opening another window.
- **下载统一由主界面处理** — 播放器中的「下载当前」会把歌曲 ID 转交主界面，与搜索页的下载按钮走同一条路径，进度和日志集中在主界面。若主界面未打开，会提示无法连接。
- **Downloads are handled by the main window** — The player's "Download Current" hands the song ID to the main window, using the same path as the search page's download button. Progress and logs stay in one place. If the main window isn't running, the player reports that it can't reach it.
- **试听版判定** — 时长 ≤ 40 秒的下载结果会被移到 `rejected_trial/`；未安装 mutagen 时退化为按文件大小判断（小于 1 MB 的 MP3 / FLAC）。
- **Trial detection** — Downloads of 40s or less are moved to `rejected_trial/`; without mutagen it falls back to file size (MP3 / FLAC under 1 MB).

## 数据与配置 / Data & Config

配置文件优先存放在程序同级的 `config/` 目录；若该目录不可写，则回退到用户数据目录（Windows 为 `%LOCALAPPDATA%\MusicPlayer`，类 Unix 为 `~/.local/share/MusicPlayer`）。

Config files live in `config/` next to the executable. If that directory isn't writable, they fall back to the user data directory (`%LOCALAPPDATA%\MusicPlayer` on Windows, `~/.local/share/MusicPlayer` on Unix-like systems).

| 文件 / File | 用途 / Purpose |
|------|------|
| `auth.json` | 网易云登录状态 / Netease login state |
| `playlists.json` | 播放列表 / Playlists |
| `recent_played.json` | 最近播放 / Recently played |
| `library_cache.json` | 本地曲库缓存 / Local library cache |

在线播放缓存位于程序同级的 `cache/`（不可写时回退到用户数据目录下的 `cache/`）。

Online playback cache lives in `cache/` next to the executable (falling back to `cache/` under the user data directory).

默认下载目录是程序同级的 `downloads/`（不可写时回退到 `~/Downloads/MusicPlayer`），试听版文件会放在该目录下的 `rejected_trial/`。

The default download directory is `downloads/` next to the executable (falling back to `~/Downloads/MusicPlayer` when not writable); trial files go to `rejected_trial/` inside it.

其余界面设置（主题、语言、缓存上限、均衡器等）通过 `QSettings("netease_downloader", "settings")` 保存。

Other UI settings (theme, language, cache limit, equalizer, etc.) are stored via `QSettings("netease_downloader", "settings")`.

运行日志：`%TEMP%\MusicPlayer.log`（Windows）。

Runtime log: `%TEMP%\MusicPlayer.log` (Windows).

## 项目结构 / Project Structure

```
Music_Player/
├── main.py                      # 入口，区分主界面与独立播放器 / entry point
├── version.py                   # 版本号与构建日期 / version and build date
├── requirements.txt
├── core/                        # API、下载、音频、曲库、IPC 等 / API, download, audio, library, IPC
│   ├── api_client.py            # 网易云 API 封装 / Netease API wrapper
│   ├── api_installer.py         # 一键安装 Node.js 与 API / one-click API installer
│   ├── audio_engine.py          # ffmpeg + sounddevice 播放引擎 / playback engine
│   ├── downloader.py            # 下载任务线程 / download worker thread
│   ├── local_library.py         # 本地曲库扫描 / local library scanner
│   ├── single_instance.py       # 单实例锁与 IPC / instance lock and IPC
│   └── smtc_manager.py          # Windows SMTC 桥接 / Windows SMTC bridge
├── ui/
│   ├── main_window.py           # 主界面 / main window
│   ├── download_panel.py        # 下载参数面板 / download panel
│   ├── search_dialog.py         # 搜索与试听 / search and preview
│   ├── deepseek_chat.py         # AI 助手 / AI assistant
│   └── local_player/            # 独立播放器 / standalone player
├── language/                    # zh_cn.json / en_us.json
├── resources/themes/            # dark.qss / light.qss
└── smtc_bridge/                 # C++ SMTC 桥接源码与 DLL / SMTC bridge source and DLL
```

## 从源码构建 / Building from Source

```bash
pip install -r requirements.txt
python -m PyInstaller --noconfirm --clean --windowed \
  --name MusicPlayer \
  --add-data "language;language" \
  --add-data "resources;resources" \
  main.py
```

SMTC 需要额外的桥接 DLL。仓库内的 `打包.bat` 会自动调用 MSVC 编译 `smtc_bridge/smtc_bridge.cpp` 并复制到输出目录；缺少该 DLL 时播放器仍可运行，只是没有系统媒体控制。

SMTC requires an extra bridge DLL. The bundled `打包.bat` compiles `smtc_bridge/smtc_bridge.cpp` with MSVC and copies it into the output directory; without it the player still runs, just without system media control.

## 更新日志 / Changelog

见 [RELEASE_NOTES.md](RELEASE_NOTES.md)。See [RELEASE_NOTES.md](RELEASE_NOTES.md).

## 许可证 / License

MIT


NeteaseCloudMusicApi Enhanced 也炸了😡😡😡，等有新API我再维护😡😡😡
NeteaseCloudMusicApi Enhanced is gone too 😡😡😡. Once there's a new API, I'll maintain it again 😡😡😡
