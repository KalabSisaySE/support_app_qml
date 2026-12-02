# Macrosoft Connect Service Manager

A focused Windows desktop application for managing a **Macrosoft Connect**
installation with PySide6/QML.

Unlike the 1.x support suite, this edition only handles local service
management. It contains **no OBS, recording, PeerTube, account authentication,
websocket or other online integration**.

## Features

- Install or uninstall Macrosoft Connect.
- Start the installed application.
- Start/stop the Windows service.
- Read and copy the local RustDesk ID.
- Live installation/service status and progress.
- Installer download (optional Cloudflare headers via environment variables).
- Advisory Authenticode verification before running the installer.
- Diagnostics bundle (status summary + rotated logs).
- Persistent window/page state and dark/light theme.
- Local-only configuration and logging.

## Requirements

- Windows 10/11 x64
- Python 3.13
- Administrator rights for installation and service changes

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

## Run

```powershell
python main.py
```

## Quality checks

```powershell
python -m ruff check .
python -m pyright
python -m pytest
```

## Build

```powershell
python build_project.py
```

The script renders version metadata from `support_app/version.py`, builds with
`MacrosoftSupport.spec`, and prepares the Inno Setup sources in `output/`.
A tag-driven GitHub Actions workflow builds and publishes the installer.

## Configuration

- Settings: `%APPDATA%\MacrosoftSupport\config.json`
- Logs: `%APPDATA%\MacrosoftSupport\support_app.log`
- Installer access code: `installer_path.txt` next to the executable
- Optional download credentials: `CF_ACCESS_CLIENT_ID`,
  `CF_ACCESS_CLIENT_SECRET`
- Optional download base: `MACROSOFT_DOWNLOAD_BASE_URL`
- User mode: `config.json` → `user_type` (`lectoure` or `client`) or `USER_TYPE`
  environment variable; defaults to `lectoure`.
