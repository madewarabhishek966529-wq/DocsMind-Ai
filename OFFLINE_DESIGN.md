# Offline design notes

- UI assets are packaged with Electron; no remote fonts/scripts/assets.
- Local API binds only to `127.0.0.1`.
- SQLite, source files and exports remain on-device.
- AI inference uses a local GGUF model via llama.cpp.
- No telemetry or cloud API calls are implemented.

A fresh computer still needs the runtime, dependencies and optional model installed. Prepare an offline installer/dependency cache if the target machine must never connect to the internet, including during setup.

Production checklist: package backend with PyInstaller; package Electron with electron-builder; add model selector and RAM guidance; add OCR engine/language packs; test with network disabled; add project delete/export controls, robust chunking, document versioning, automated tests and installer signing.
