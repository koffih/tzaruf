"""OCR (Optical Character Recognition) engines for Tzaruf."""

from tzaruf.ocr.tesseract import TesseractOCR
from tzaruf.ocr.easyocr_engine import EasyOCREngine
from tzaruf.ocr.ensemble import EnsembleOCR

__all__ = ["TesseractOCR", "EasyOCREngine", "EnsembleOCR"]

