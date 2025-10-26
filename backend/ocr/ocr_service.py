import pytesseract
from PIL import Image
from typing import Optional
from langdetect import detect

class OCRService:
    @staticmethod
    def extract_text(image_path: str) -> Optional[str]:
        """
        Extracts text from an image using Tesseract OCR.
        :param image_path: Path to the image to process
        :return: Extracted text or None if an error occurs
        """
        try:
            pytesseract.pytesseract.tesseract_cmd = 'C:/Program Files/Tesseract-OCR/tesseract.exe'
            img = Image.open(image_path)
            text = pytesseract.image_to_string(img, lang='eng+fra')
            lang = detect(text)
            if lang == 'fr':
                text = pytesseract.image_to_string(img, lang='fra')
            elif lang == 'en':
                text = pytesseract.image_to_string(img, lang='eng')
            return text.strip()
        except Exception as e:
            print(f"OCR error : {e}")
            return None
