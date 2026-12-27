import io
import shutil
from pathlib import Path
import fitz  # PyMuPDF
from PIL import Image
import pytesseract

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif", ".webp"}

# Auto-detect default Windows Tesseract installation if not in PATH
if not shutil.which("tesseract"):
    default_win_path = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    if default_win_path.exists():
        pytesseract.pytesseract.tesseract_cmd = str(default_win_path)


class LocalOCREngine:
    def extract_from_image_bytes(self, image_bytes: bytes) -> str:
        image = Image.open(io.BytesIO(image_bytes))
        return pytesseract.image_to_string(image).strip()

    def extract_from_image(self, file_path: Path) -> str:
        return self.extract_from_image_bytes(file_path.read_bytes())

    def extract_from_pdf(self, file_path: Path, force_ocr: bool = False, dpi: int = 200) -> str:
        doc = fitz.open(file_path)
        pages_text = []

        for page_num, page in enumerate(doc, start=1):
            text = "" if force_ocr else page.get_text("text").strip()
            if not text:
                pix = page.get_pixmap(dpi=dpi)
                text = self.extract_from_image_bytes(pix.tobytes("png"))
            pages_text.append(f"--- Page {page_num} ---\n{text}")

        doc.close()
        return "\n\n".join(pages_text)

    def extract(self, file_path: Path, force_ocr: bool = False) -> str:
        ext = file_path.suffix.lower()
        if ext in IMAGE_EXTENSIONS:
            return self.extract_from_image(file_path)
        if ext == ".pdf":
            return self.extract_from_pdf(file_path, force_ocr=force_ocr)
        raise ValueError(f"Unsupported file type: {ext}")