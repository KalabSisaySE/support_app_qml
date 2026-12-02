# Changelog

## 2.0.0 — clean service-manager edition

A deliberately smaller, local-only rewrite.

### Added

- Focused service-management UI (install, start app, service toggle, RustDesk
  ID, refresh).
- Typed local settings with atomic writes and 1.x config migration.
- Lazy app identity resolved from local configuration (no network at import).
- Rotating file logging and a one-click diagnostics bundle.
- Advisory Authenticode verification for downloaded installers.
- Persistent window/page state and a dark/light theme.
- Tests for settings, identity, service paths, RustDesk handling, backend
  actions, tasks and diagnostics.
- CI (ruff, pyright, pytest) and a tag-driven release workflow.

### Removed

- OBS installation, control and websocket integration.
- Recording, RTMP/PeerTube streaming and upload retry queue.
- Account authentication, support websocket and online user/ID reporting.
- Microphone/camera/browser permission management.
- Pre-flight checks and cloud identity lookups.
- Hardcoded Cloudflare credentials (now optional environment variables).

## 1.0.0 — legacy baseline

- Original Macrosoft Support application (`legacy-v1.0.0` tag).
