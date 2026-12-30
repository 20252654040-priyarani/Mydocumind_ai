import io, math, re
from collections import Counter
import pandas as pd, pdfplumber, pytesseract
from PIL import Image
from docx import Document
from pptx import Presentation

MAX_MB, MAX_PAGES = 50, 200
TYPES = ["pdf", "docx", "xlsx", "csv", "pptx", "txt", "md", "png", "jpg", "jpeg"]

def extract(name, data):
    """Return [(location, text)] or raise ValueError with a readable reason."""
    ext = name.rsplit(".", 1)[-1].lower()
    if ext not in TYPES: raise ValueError("Unsupported file type")
    if len(data) > MAX_MB * 1024 * 1024: raise ValueError(f"File is over {MAX_MB} MB")
    f, out = io.BytesIO(data), []
    if ext == "pdf":
        with pdfplumber.open(f) as pdf:
            if len(pdf.pages) > MAX_PAGES: raise ValueError(f"PDF is over {MAX_PAGES} pages; split it")
            for i, p in enumerate(pdf.pages, 1):
                text = p.extract_text() or ""
                if len(text.strip()) < 20:  # scanned page
                    text = pytesseract.image_to_string(p.to_image(resolution=200).original)
                out.append((f"page {i}", text))
    elif ext == "docx":
        d = Document(f)
        rows = [" | ".join(c.text for c in r.cells) for t in d.tables for r in t.rows]
        out = [("document", "\n".join([p.text for p in d.paragraphs] + rows))]
    elif ext == "pptx":
        for i, s in enumerate(Presentation(f).slides, 1):
            parts = []
            for sh in s.shapes:
                if sh.has_text_frame: parts.append(sh.text_frame.text)
                if sh.has_table:
                    parts += [" | ".join(c.text for c in r.cells) for r in sh.table.rows]
            out.append((f"slide {i}", "\n".join(parts)))
    elif ext in ("xlsx", "csv"):
        sheets = pd.read_excel(f, sheet_name=None) if ext == "xlsx" else {"data": pd.read_csv(f)}
        for sheet, df in sheets.items():
            for i in range(0, len(df), 40):
                out.append((f"{sheet}, rows {i+1}-{min(i+40, len(df))}", df.iloc[i:i+40].to_csv(index=False)))
    elif ext in ("txt", "md"):
        out = [("text", data.decode("utf-8", errors="replace"))]
    else:
        out = [("image", pytesseract.image_to_string(Image.open(f)))]
    out = [(loc, t.strip()) for loc, t in out if t.strip()]
    if not out: raise ValueError("No readable text found")
    return out

def chunk(name, sections, size=1500, overlap=200):
    return [{"doc": name, "loc": loc, "text": t[i:i+size]}
            for loc, t in sections for i in range(0, len(t), size - overlap)]

def words(s): return re.findall(r"\w+", s.lower())

def search(chunks, query, k=8):
    """BM25 keyword ranking. Falls back to the first chunks (e.g. 'summarise this')."""
    if not chunks: return []
    tf = [Counter(words(c["text"])) for c in chunks]
    avg = sum(sum(t.values()) for t in tf) / len(tf) or 1
    q = set(words(query))
    df = {w: sum(w in t for t in tf) for w in q}
    def score(t):
        n = sum(t.values())
        return sum(math.log(1 + (len(tf)-df[w]+.5)/(df[w]+.5)) * t[w]*2.5/(t[w]+1.5*(.25+.75*n/avg)) for w in q if t[w])
    ranked = sorted(((score(t), i) for i, t in enumerate(tf)), key=lambda x: -x[0])
    hits = [chunks[i] for s, i in ranked[:k] if s > 0]
    return hits or chunks[:k]
