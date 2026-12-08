import json, os, re
from pathlib import Path

def extract_text(filename, raw):
    suffix = Path(filename).suffix.lower()
    if suffix in ('.txt','.md','.csv'):
        for enc in ('utf-8-sig','utf-8','cp1252','latin-1'):
            try: return raw.decode(enc)
            except UnicodeDecodeError: pass
    if suffix == '.pdf':
        import fitz
        return '\n'.join(p.get_text('text') for p in fitz.open(stream=raw, filetype='pdf'))
    if suffix == '.docx':
        from docx import Document
        import io
        return '\n'.join(p.text for p in Document(io.BytesIO(raw)).paragraphs)
    raise ValueError('Supported files: TXT, MD, CSV, PDF and DOCX')
def rule_based_organize(text):
    lines = [re.sub(r'\s+',' ',x).strip() for x in text.replace('\r','\n').split('\n') if x.strip()]
    pattern = re.compile(r'^(?:q(?:uestion)?\s*)?\d{1,3}\s*[\).:-]\s*|^q(?:uestion)?\s*\d+\b', re.I)
    groups=[]; current=[]
    for line in lines:
        if pattern.match(line) and current: groups.append(current); current=[]
        current.append(line)
    if current: groups.append(current)
    sections=[]
    for i,g in enumerate(groups,1):
        first=g[0]; isq=bool(pattern.match(first) or first.endswith('?') or re.match(r'^(define|explain|describe|differentiate|list|what|why|how|state|write)\b',first,re.I))
        sections.append({'id':i,'type':'question_answer' if isq else 'content','heading':first[:120] if isq else f'Section {i}','content':'\n'.join(g)})
    return {'title':'Organized Document','mode':'rule_based','sections':sections,'warnings':['Rule-based organization is active. Review grouping before exporting.']}
def local_ai_organize(text):
    model=os.environ.get('DOCUMIND_MODEL_PATH','').strip()
    if not model or not Path(model).is_file(): return None
    from llama_cpp import Llama
    llm=Llama(model_path=model,n_ctx=4096,verbose=False)
    prompt=f'''Organize these notes without inventing facts. Return only JSON: {{"title":"...","sections":[{{"heading":"...","type":"heading|question_answer|content","content":"..."}}],"warnings":[]}}. Group related material. If matching an answer to a question is uncertain, keep it separate and add a warning. Preserve all useful information.\nTEXT:\n{text[:18000]}\nJSON:'''
    output=llm(prompt,max_tokens=2500,temperature=0.1)['choices'][0]['text'].strip(); match=re.search(r'\{.*\}',output,re.S)
    if not match: raise ValueError('Local model did not return valid JSON')
    data=json.loads(match.group(0)); data['mode']='local_ai'; data.setdefault('warnings',[]); data.setdefault('sections',[]); return data
def organize(text,use_ai=True):
    if use_ai:
        try:
            result=local_ai_organize(text)
            if result: return result
        except Exception as exc:
            fallback=rule_based_organize(text); fallback['warnings'].append(f'Local AI failed; rule-based fallback used: {exc}'); return fallback
    return rule_based_organize(text)
