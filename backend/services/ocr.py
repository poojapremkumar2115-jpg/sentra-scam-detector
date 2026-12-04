import io
import os
import pytesseract
from PIL import Image, ImageOps

# Use Windows install path locally if present; Linux/Docker uses PATH automatically
WINDOWS_TESSERACT = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(WINDOWS_TESSERACT):
    pytesseract.pytesseract.tesseract_cmd = WINDOWS_TESSERACT

def extract_text_from_image(image_bytes: bytes) -> str:
    image = Image.open(io.BytesIO(image_bytes))
    # Convert to grayscale and boost contrast for cleaner SMS/WhatsApp screenshot OCR
    gray = ImageOps.grayscale(image)
    gray = ImageOps.autocontrast(gray)
    text = pytesseract.image_to_string(image, lang="eng+mal")
    # Clean up extra blank lines and whitespace
    cleaned = " ".join(text.split())
    return cleaned.strip()