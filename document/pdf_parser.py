# indexing/loader.py
import pdfplumber

def load_pdf_text(pdf_path: str) -> str:
    all_text = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages[:-1]:
            text = page.extract_text()
            if text:
                all_text.append(text)
    return "\n".join(all_text)


