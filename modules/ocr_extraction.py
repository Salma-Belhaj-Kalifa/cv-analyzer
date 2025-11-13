import pytesseract
from PIL import Image
import fitz  # PyMuPDF
import docx
import easyocr
import numpy as np

def extract_text(file):
    """
    Extrait le texte d'un CV (PDF, DOCX, TXT ou image).
    """
    ext = file.name.split(".")[-1].lower()
    text = ""
    if ext == "pdf":
        pdf = fitz.open(stream=file.read(), filetype="pdf")
        for page in pdf:
            text += page.get_text("text")
        pdf.close()
    elif ext == "docx":
        doc = docx.Document(file)
        text = "\n".join([p.text for p in doc.paragraphs])
    elif ext == "txt":
        text = file.read().decode("utf-8")
    else:
        # Assume image
        image = Image.open(file)
        text = pytesseract.image_to_string(image)
        # Fallback to EasyOCR if Tesseract fails
        if not text.strip():
            reader = easyocr.Reader(['en', 'fr'])
            results = reader.readtext(np.array(image))
            text = " ".join([res[1] for res in results])
    return text.strip()
