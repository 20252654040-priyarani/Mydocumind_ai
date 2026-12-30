# DocuMind AI
Ask questions about PDF, scanned PDF, DOCX, XLSX, PPTX, CSV, TXT and image files.

## Run
1. Install Python 3.10+ and Tesseract OCR (Windows: UB Mannheim installer, add it to PATH).
2. `pip install -r requirements.txt`
3. Get a key at aistudio.google.com/apikey, then set it:
   - PowerShell: `$env:GEMINI_API_KEY="your-key"`
   - Mac/Linux: `export GEMINI_API_KEY="your-key"`
4. `streamlit run app.py`

## Deploy (Streamlit Community Cloud)
1. Push this folder to GitHub.
2. At share.streamlit.io, create an app with `app.py`.
3. In the app's Secrets add `GEMINI_API_KEY = "your-key"`. `packages.txt` installs Tesseract.

## Limits
Keyword search (not embeddings). OCR reads English by default. 50 MB and 200 PDF pages per file.
