import io
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from pptx import Presentation
import pandas as pd
from docs import extract, chunk, search

def save(fn):
    b = io.BytesIO(); fn(b); return b.getvalue()
img = Image.new("RGB", (1000, 200), "white")
ImageDraw.Draw(img).text((30, 60), "Invoice total is 4500 rupees", fill="black", font=ImageFont.load_default(size=48))
d = Document(); d.add_paragraph("Invoice total is 4500 rupees")
p = Presentation(); p.slides.add_slide(p.slide_layouts[0]).shapes.title.text = "Invoice total is 4500 rupees"
df = pd.DataFrame({"item": ["Invoice"], "total": [4500]})
cases = {
 "scan.pdf": save(lambda b: img.save(b, "PDF", resolution=100)),
 "a.png": save(lambda b: img.save(b, "PNG")),
 "a.docx": save(d.save), "a.pptx": save(p.save),
 "a.xlsx": save(lambda b: df.to_excel(b, index=False)),
 "a.csv": df.to_csv(index=False).encode(),
 "a.txt": b"Invoice total is 4500 rupees",
}
for n, data in cases.items():
    hits = search(chunk(n, extract(n, data)), "invoice total")
    print("PASS" if "4500" in hits[0]["text"] else "FAIL", n)
for n, data in {"bad.exe": b"x", "empty.txt": b"", "broken.pdf": b"junk"}.items():
    try: extract(n, data); print("FAIL", n)
    except Exception as e: print("PASS rejects", n, type(e).__name__)
