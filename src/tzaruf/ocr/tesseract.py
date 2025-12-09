"""Tesseract OCR engine implementation."""

import shutil
from pathlib import Path
from typing import List

import pytesseract
from PIL import Image

from tzaruf.ocr.base import OCREngine, OCRResult


class TesseractOCR(OCREngine):
    """Tesseract OCR engine.

    Industry-standard OCR engine with excellent accuracy
    for printed text.

    Examples:
        >>> ocr = TesseractOCR(languages=["eng", "fra"])
        >>> result = await ocr.recognize(Path("scan.jpg"))
        >>> print(result.text)
    """

    def __init__(self, languages: List[str]):
        """Initialize Tesseract OCR.

        Args:
            languages: List of language codes (Tesseract format: eng, fra, deu, etc.)
        """
        super().__init__(languages)

    def is_available(self) -> bool:
        """Check if Tesseract is installed."""
        return shutil.which("tesseract") is not None

    async def recognize(self, image_path: Path) -> OCRResult:
        """Perform OCR using Tesseract.

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with extracted text
        """
        if not self.is_available():
            raise RuntimeError("Tesseract not installed. Install with: apt-get install tesseract-ocr")

        self.logger.info("Running Tesseract OCR", image=str(image_path))

        try:
            # Open image
            image = Image.open(image_path)

            # Convert language codes (eng, fra, etc.)
            lang_string = "+".join(self.languages)

            # Perform OCR
            text = pytesseract.image_to_string(image, lang=lang_string)

            # Get confidence data
            data = pytesseract.image_to_data(image, lang=lang_string, output_type=pytesseract.Output.DICT)

            # Calculate average confidence
            confidences = [int(conf) for conf in data['conf'] if conf != '-1']
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            avg_confidence = avg_confidence / 100.0  # Convert to 0-1 scale

            word_count = len(text.split())
            char_count = len(text)

            self.logger.info(
                "Tesseract OCR completed",
                words=word_count,
                confidence=f"{avg_confidence:.2f}",
            )

            return OCRResult(
                text=text,
                confidence=avg_confidence,
                language=lang_string,
                word_count=word_count,
                char_count=char_count,
            )

        except Exception as e:
            self.logger.error("Tesseract OCR failed", error=str(e))
            raise RuntimeError(f"Tesseract OCR failed: {e}")

