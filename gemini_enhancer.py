import os
from pathlib import Path
import fitz  # PyMuPDF
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"


def _get_client() -> genai.Client:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it to your .env file.")
    return genai.Client(api_key=api_key)


def clean_ocr_text(raw_text: str) -> str:
    if not raw_text.strip():
        return ""
    client = _get_client()
    prompt = (
        "Clean up the following raw OCR text. Fix obvious character recognition typos, "
        "restore broken line wraps, and format the content cleanly in Markdown without "
        "inventing or removing information.\n\n"
        f"{raw_text}"
    )
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text or raw_text


def vision_ocr_bytes(image_bytes: bytes, mime_type: str = "image/png") -> str:
    client = _get_client()
    prompt = (
        "Transcribe all visible text, tables (as Markdown tables), and structured content "
        "from this image accurately. Output only the extracted content."
    )
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            prompt,
        ],
    )
    return response.text or ""


def vision_ocr_file(file_path: Path, dpi: int = 200) -> str:
    ext = file_path.suffix.lower()
    if ext == ".pdf":
        doc = fitz.open(file_path)
        pages = []
        for page_num, page in enumerate(doc, start=1):
            pix = page.get_pixmap(dpi=dpi)
            text = vision_ocr_bytes(pix.tobytes("png"), mime_type="image/png")
            pages.append(f"--- Page {page_num} ---\n{text}")
        doc.close()
        return "\n\n".join(pages)

    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".bmp": "image/bmp",
        ".tiff": "image/tiff",
        ".tif": "image/tiff",
    }
    mime_type = mime_map.get(ext, "image/png")
    return vision_ocr_bytes(file_path.read_bytes(), mime_type=mime_type)