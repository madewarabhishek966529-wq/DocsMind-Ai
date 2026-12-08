# DocuMind AI — Offline Windows Desktop Starter

A local-first Electron app starter for turning messy notes, question banks and documents into organized editable content and PDFs.

## Offline architecture
- No Supabase, cloud database, cloud storage or hosted AI API.
- SQLite stores project metadata locally.
- Python/FastAPI processes files on `127.0.0.1` only.
- Optional local AI uses llama.cpp with a GGUF model.
- A built-in rule-based organizer works without a model.
- TXT, Markdown, CSV, PDF and DOCX text extraction; PDF export.

**The ZIP does not include model weights.** GGUF models are often multiple GB and have individual licenses. Download a compatible instruction model separately, put it in `models/`, and set `DOCUMIND_MODEL_PATH`. No API key is needed. First-time dependency/model setup requires internet or an offline installer bundle; processing itself can run offline afterward.

## Requirements
Windows 10/11 64-bit, Node.js 20+, Python 3.10–3.12. 8 GB RAM for rule-based mode; 16 GB+ recommended for local AI.

## Run (PowerShell)
```powershell
npm install
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
pip install llama-cpp-python
```
The last command is optional. On Windows, llama-cpp-python may require a compatible compiler/build setup; follow its official installation instructions.

Add a `.gguf` model under `models\`, then:
```powershell
$env:DOCUMIND_MODEL_PATH = "$PWD\models\your-model.gguf"
npm start
```
Without a model, the app uses the clearly-labelled built-in organizer. It is not generative AI.

## Starter features
- Desktop shell and local-only API
- Paste text or import TXT/PDF/DOCX/MD/CSV
- Basic question/answer and section detection
- Optional local GGUF model
- Editable result preview and PDF export
- Local SQLite project metadata/history endpoint

## Not yet production-complete
OCR for scans/images, robust chunking, full project reopen/edit flow, duplicate detection, missing-answer review, tests, packaged installer, code signing and bundled backend are future tasks. This is a development starter, not a finished commercial product.

## Structure
`electron/` desktop shell · `ui/` interface · `backend/` local API/organizer · `models/` optional GGUF · `scripts/` helper · `data/` runtime files.

For production, bundle the Python backend with PyInstaller and Electron with electron-builder. Ship the model as a separate optional model pack or let users select a model file. Keep the API bound to loopback; do not expose it to the LAN.
