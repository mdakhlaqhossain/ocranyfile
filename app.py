import io
import os
import tempfile
import zipfile
from pathlib import Path

import fitz  # PyMuPDF
import streamlit as st
from dotenv import load_dotenv

from gemini_enhancer import clean_ocr_text, vision_ocr_file
from ocr_engine import IMAGE_EXTENSIONS, LocalOCREngine

load_dotenv()

st.set_page_config(page_title="OCR Any File", page_icon="📄", layout="wide")


@st.cache_resource
def get_local_engine() -> LocalOCREngine:
    return LocalOCREngine()


def run_ocr(file_bytes: bytes, filename: str, mode: str, force_ocr: bool, dpi: int) -> str:
    ext = Path(filename).suffix.lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(file_bytes)
        tmp_path = Path(tmp.name)

    try:
        local_engine = get_local_engine()

        if mode == "gemini":
            return vision_ocr_file(tmp_path, dpi=dpi)

        if ext == ".pdf":
            raw_text = local_engine.extract_from_pdf(tmp_path, force_ocr=force_ocr, dpi=dpi)
        else:
            raw_text = local_engine.extract_from_image(tmp_path)

        if mode == "hybrid":
            return clean_ocr_text(raw_text)
        return raw_text
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def render_pdf_page(file_bytes: bytes, page_index: int, dpi: int = 150) -> tuple[bytes, int]:
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    total_pages = len(doc)
    page = doc[page_index]
    pix = page.get_pixmap(dpi=dpi)
    img_bytes = pix.tobytes("png")
    doc.close()
    return img_bytes, total_pages


def build_zip(results: dict[str, str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname, text in results.items():
            stem = Path(fname).stem
            zf.writestr(f"{stem}.md", text)
    return buf.getvalue()


# --- Session State ---
if "ocr_results" not in st.session_state:
    st.session_state["ocr_results"] = {}

# --- Sidebar ---
with st.sidebar:
    st.header("Settings")
    mode = st.selectbox(
        "OCR Mode",
        options=["local", "hybrid", "gemini"],
        format_func=lambda m: {
            "local": "Local (100% Free & Offline)",
            "hybrid": "Hybrid (Local OCR + Gemini Cleanup)",
            "gemini": "Gemini Vision OCR (Best for tables/handwriting)",
        }[m],
    )

    force_ocr = st.checkbox(
        "Force OCR on PDFs",
        value=False,
        help="Ignore embedded selectable PDF text and OCR every page as an image.",
    )
    dpi = st.slider("PDF Render DPI", min_value=100, max_value=300, value=200, step=25)

    st.divider()
    api_key_input = st.text_input(
        "Gemini API Key (optional)",
        type="password",
        help="Overrides GEMINI_API_KEY from .env for this session.",
    )
    if api_key_input:
        os.environ["GEMINI_API_KEY"] = api_key_input

    has_key = bool(os.getenv("GEMINI_API_KEY"))
    if mode in ("hybrid", "gemini"):
        if has_key:
            st.success("Gemini API key detected.")
        else:
            st.warning("No GEMINI_API_KEY found. Add it to .env or paste it above.")

# --- Main UI ---
st.title("📄 OCR Any File")
st.caption("Attach images or PDFs, inspect the document side-by-side, and download extracted text.")

allowed_exts = [ext.lstrip(".") for ext in sorted(IMAGE_EXTENSIONS)] + ["pdf"]
uploaded_files = st.file_uploader(
    "Attach file(s)",
    type=allowed_exts,
    accept_multiple_files=True,
)

if uploaded_files:
    col_run, col_clear = st.columns([1, 5])
    with col_run:
        run_clicked = st.button("🚀 Run OCR", type="primary", use_container_width=True)
    with col_clear:
        if st.button("Clear Results"):
            st.session_state["ocr_results"] = {}
            st.rerun()

    if run_clicked:
        progress = st.progress(0, text="Starting OCR...")
        for idx, uf in enumerate(uploaded_files, start=1):
            progress.progress(idx / len(uploaded_files), text=f"Processing {uf.name}...")
            try:
                text = run_ocr(uf.getvalue(), uf.name, mode, force_ocr, dpi)
                st.session_state["ocr_results"][uf.name] = text
            except Exception as exc:
                st.error(f"Failed on {uf.name}: {exc}")
        progress.empty()

    # File selector for side-by-side checking
    file_map = {uf.name: uf for uf in uploaded_files}
    selected_name = st.selectbox("Select file to check & download", options=list(file_map.keys()))
    selected_file = file_map[selected_name]
    file_bytes = selected_file.getvalue()
    is_pdf = Path(selected_name).suffix.lower() == ".pdf"

    left_col, right_col = st.columns(2, gap="large")

    # Left: Visual Check
    with left_col:
        st.subheader("Original File")
        if is_pdf:
            try:
                doc = fitz.open(stream=file_bytes, filetype="pdf")
                total_pages = len(doc)
                doc.close()
                page_num = 1
                if total_pages > 1:
                    page_num = st.number_input(
                        f"Page (1 - {total_pages})",
                        min_value=1,
                        max_value=total_pages,
                        value=1,
                        step=1,
                    )
                page_img, _ = render_pdf_page(file_bytes, page_num - 1)
                st.image(page_img, caption=f"{selected_name} — Page {page_num}/{total_pages}", use_container_width=True)
            except Exception as exc:
                st.error(f"Could not preview PDF: {exc}")
        else:
            st.image(file_bytes, caption=selected_name, use_container_width=True)

    # Right: Extracted Output & Download
    with right_col:
        st.subheader("Extracted Output")
        extracted = st.session_state["ocr_results"].get(selected_name)

        if extracted is None:
            st.info("Click **Run OCR** above to extract text from your attached file(s).")
        else:
            tab_edit, tab_md = st.tabs(["Edit / Copy", "Markdown Preview"])

            with tab_edit:
                edited_text = st.text_area(
                    "Extracted Text (editable before downloading)",
                    value=extracted,
                    height=480,
                    key=f"editor_{selected_name}",
                )
                st.session_state["ocr_results"][selected_name] = edited_text

            with tab_md:
                st.markdown(st.session_state["ocr_results"][selected_name])

            final_text = st.session_state["ocr_results"][selected_name]
            stem = Path(selected_name).stem

            dl1, dl2, dl3 = st.columns(3)
            with dl1:
                st.download_button(
                    "⬇️ Download .md",
                    data=final_text,
                    file_name=f"{stem}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
            with dl2:
                st.download_button(
                    "⬇️ Download .txt",
                    data=final_text,
                    file_name=f"{stem}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            with dl3:
                if len(st.session_state["ocr_results"]) > 1:
                    st.download_button(
                        "⬇️ All (.zip)",
                        data=build_zip(st.session_state["ocr_results"]),
                        file_name="ocr_results.zip",
                        mime="application/zip",
                        use_container_width=True,
                    )
else:
    st.info("Upload one or more PNG, JPG, WEBP, TIFF, BMP, or PDF files to begin.")