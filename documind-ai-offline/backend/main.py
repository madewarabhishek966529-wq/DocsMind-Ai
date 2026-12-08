import os, sqlite3, uuid, json
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from xml.sax.saxutils import escape
from organizer import extract_text, organize

BASE = Path(os.environ.get('DOCUMIND_DATA_DIR', Path(__file__).resolve().parents[1] / 'data'))
EXPORTS = BASE / 'exports'; EXPORTS.mkdir(parents=True, exist_ok=True)
DB = BASE / 'documind.sqlite3'
with sqlite3.connect(DB) as con:
    con.execute('CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, title TEXT NOT NULL, source_text TEXT NOT NULL, organized_json TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)')
app = FastAPI(title='DocuMind Local API')
app.add_middleware(CORSMiddleware, allow_origins=['file://', 'null'], allow_methods=['*'], allow_headers=['*'])
class ProcessRequest(BaseModel):
    text: str
    title: str = 'My Document'
    use_ai: bool = True
class SaveRequest(BaseModel):
    project_id: str | None = None
    title: str
    source_text: str = ''
    organized: dict
@app.get('/health')
def health():
    model = os.environ.get('DOCUMIND_MODEL_PATH', '')
    return {'status':'ok', 'local_ai_configured':bool(model and Path(model).is_file())}
@app.post('/extract')
async def upload_file(file: UploadFile = File(...)):
    raw = await file.read()
    if len(raw) > 30 * 1024 * 1024: raise HTTPException(413, 'File exceeds 30 MB starter limit')
    try: return {'filename':file.filename, 'text':extract_text(file.filename or 'upload.txt', raw)}
    except Exception as exc: raise HTTPException(400, str(exc))
@app.post('/process')
def process(req: ProcessRequest):
    if not req.text.strip(): raise HTTPException(400, 'Please provide some text')
    result = organize(req.text, req.use_ai); result['title'] = req.title or result.get('title','Organized Document'); return result
@app.post('/save')
def save(req: SaveRequest):
    pid = req.project_id or str(uuid.uuid4())
    with sqlite3.connect(DB) as con:
        con.execute('INSERT OR REPLACE INTO projects(id,title,source_text,organized_json) VALUES(?,?,?,?)', (pid, req.title, req.source_text, json.dumps(req.organized, ensure_ascii=False)))
    return {'project_id':pid, 'saved':True}
@app.get('/projects')
def projects():
    with sqlite3.connect(DB) as con: rows = con.execute('SELECT id,title,created_at FROM projects ORDER BY created_at DESC').fetchall()
    return [{'id':r[0], 'title':r[1], 'created_at':r[2]} for r in rows]
@app.post('/export')
def export(req: SaveRequest):
    safe = ''.join(c for c in req.title if c.isalnum() or c in ' -_').strip() or 'DocuMind'
    filename = f'{safe[:60]}-{uuid.uuid4().hex[:8]}.pdf'; path = EXPORTS / filename
    styles = getSampleStyleSheet(); title_style = ParagraphStyle('DocTitle', parent=styles['Title'], textColor=colors.HexColor('#243b75'), spaceAfter=18)
    heading_style = ParagraphStyle('SectionHeading', parent=styles['Heading2'], textColor=colors.HexColor('#3156a6'), spaceBefore=12, spaceAfter=6)
    body_style = ParagraphStyle('BodyCustom', parent=styles['BodyText'], leading=15, spaceAfter=7)
    story = [Paragraph(escape(req.title), title_style), Spacer(1,8)]
    for section in req.organized.get('sections', []):
        heading, content = section.get('heading',''), section.get('content','')
        if heading: story.append(Paragraph(escape(str(heading)), heading_style))
        for line in str(content).splitlines():
            if line.strip(): story.append(Paragraph(escape(line), body_style))
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=20*mm, bottomMargin=20*mm, title=req.title); doc.build(story)
    return {'filename':filename}
@app.get('/export/{filename}')
def get_export(filename: str):
    from fastapi.responses import FileResponse
    path = EXPORTS / Path(filename).name
    if not path.is_file(): raise HTTPException(404, 'Export not found')
    return FileResponse(path, media_type='application/pdf', filename=path.name)
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=8765, log_level='warning')
