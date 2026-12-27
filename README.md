# 📄 OCR Any File (`ocranyfile`)

A free, open-source OCR web app and CLI tool that extracts text from **images and PDFs** using **100% offline local OCR** (RapidOCR or Tesseract) with an optional **Google Gemini AI** mode for handwriting, complex tables, and text cleanup.

---

## ✨ Features

- **Web UI (Streamlit):** Drag-and-drop multiple files, inspect images or flip through PDF pages side-by-side, edit extracted text, preview Markdown, and download `.md`, `.txt`, or `.zip`.
- **3 OCR Modes:**
  - `Local` — 100% free & offline OCR (no API key required).
  - `Hybrid` — Extracts text locally, then uses Gemini to fix typos, broken line wraps, and formatting.
  - `Gemini Vision` — Sends images/PDF pages directly to `gemini-2.5-flash` (best for handwriting, skewed scans, and tables).
- **Smart PDF Handling:** Reads embedded selectable PDF text automatically when available, or forces image-based OCR on scanned PDFs.
- **Supported Formats:** `PNG`, `JPG`, `JPEG`, `WEBP`, `BMP`, `TIFF`, `PDF`.

---

## 📁 Project Structure

```text
ocranyfile/
├── app.py               # Streamlit Web UI
├── ocr_engine.py        # Local offline OCR engine (RapidOCR or Tesseract)
├── gemini_enhancer.py   # Optional Google Gemini AI cleanup & Vision OCR
├── main.py              # Optional CLI runner
├── requirements.txt     # Python dependencies
├── .env                 # Local API key (do NOT commit to GitHub)
└── README.md
```

---

## 🛠️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/ocranyfile.git
cd ocranyfile
```

### 2. Create a virtual environment

> **Python version note:**
> - **Python 3.10 – 3.12:** Works directly with `rapidocr-onnxruntime` (zero extra system installs).
> - **Python 3.13+:** Use the **Tesseract** backend (`pytesseract`), since `rapidocr-onnxruntime` currently supports up to Python 3.12.

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

*(If using the **Tesseract** option on Python 3.13+, also install Tesseract OCR once:)*
- **Windows:** `winget install UB-Mannheim.TesseractOCR`
- **macOS:** `brew install tesseract`
- **Ubuntu/Debian:** `sudo apt install tesseract-ocr`

---

## 🔑 Getting a Free Google AI Studio API Key (Optional)

You only need an API key if you want to use **Hybrid** or **Gemini Vision** modes. **Local** mode works completely offline without any key.

1. Go to **[Google AI Studio](https://aistudio.google.com/)** and sign in with your Google account.
2. Click **"Get API key"** in the left sidebar (or top menu).
3. Click **"Create API key"**, select or create a Google Cloud project, and copy the generated key.
4. Create a `.env` file in the root of this project and add your key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
   *(Alternatively, you can skip creating `.env` and paste the key directly into the Web UI sidebar when needed.)*

> ⚠️ **Security Tip:** Never commit your `.env` file or API key to GitHub. Make sure `.env` is listed in `.gitignore`.

---

## 🚀 Usage

### Option 1: Web UI (Recommended)
Start the Streamlit app:
```bash
streamlit run app.py
```
Open **`http://localhost:8501`** in your browser:
1. Choose your OCR mode (`Local`, `Hybrid`, or `Gemini Vision`) in the sidebar.
2. Attach one or more images/PDFs.
3. Click **🚀 Run OCR**.
4. Review the original image/PDF page alongside the extracted text, edit if needed, and download `.md`, `.txt`, or `.zip`.

### Option 2: Command Line (Optional `main.py`)
```bash
# 100% offline local OCR
python main.py sample.pdf --mode local

# Local OCR + Gemini Markdown cleanup
python main.py scanned_doc.png --mode hybrid

# Gemini Vision OCR (best for tables/handwriting)
python main.py invoice.pdf --mode gemini

# Batch process a folder
python main.py ./documents --mode local --out ./output
```

---

## 📦 `requirements.txt` Reference

**For Python 3.12 (RapidOCR):**
```txt
rapidocr-onnxruntime>=1.3.24
pymupdf>=1.24.0
pillow>=10.0.0
google-genai>=1.0.0
python-dotenv>=1.0.1
streamlit>=1.40.0
```

**For Python 3.13+ (Tesseract):**
```txt
pytesseract>=0.3.13
pymupdf>=1.24.11
pillow>=11.0.0
google-genai>=1.0.0
python-dotenv>=1.0.1
streamlit>=1.40.0
```

---

## 📝 License

MIT License — free to use, modify, and distribute.