"""EasyOCR engine implementation."""

from pathlib import Path
from typing import List, Optional

import structlog

from tzaruf.ocr.base import OCREngine, OCRResult

logger = structlog.get_logger(__name__)


class EasyOCREngine(OCREngine):
    """EasyOCR engine using deep learning.

    More accurate for complex layouts and handwriting,
    but slower than Tesseract.

    Examples:
        >>> ocr = EasyOCREngine(languages=["en", "fr"])
        >>> result = await ocr.recognize(Path("handwritten.jpg"))
    """

    def __init__(self, languages: List[str], gpu: bool = False):
        """Initialize EasyOCR.

        Args:
            languages: List of language codes (EasyOCR format: en, fr, de, etc.)
            gpu: Use GPU acceleration if available
        """
        super().__init__(languages)
        self.gpu = gpu
        self._reader: Optional[any] = None

    def is_available(self) -> bool:
        """Check if EasyOCR is available."""
        try:
            import easyocr
            return True
        except ImportError:
            return False

    def _get_reader(self):
        """Lazy initialization of EasyOCR reader."""
        if self._reader is None:
            import easyocr
            self.logger.info("Initializing EasyOCR", languages=self.languages, gpu=self.gpu)
            self._reader = easyocr.Reader(self.languages, gpu=self.gpu)
        return self._reader

    async def recognize(self, image_path: Path) -> OCRResult:
        """Perform OCR using EasyOCR.

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with extracted text
        """
        if not self.is_available():
            raise RuntimeError("EasyOCR not installed. Install with: pip install easyocr")

        self.logger.info("Running EasyOCR", image=str(image_path))

        try:
            reader = self._get_reader()

            # Perform OCR
            results = reader.readtext(str(image_path))

            # Extract text and confidence
            text_parts = []
            confidences = []

            for (bbox, text, conf) in results:
                text_parts.append(text)
                confidences.append(conf)

            # Combine text
            full_text = " ".join(text_parts)

            # Average confidence
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

            word_count = len(full_text.split())
            char_count = len(full_text)

            self.logger.info(
                "EasyOCR completed",
                words=word_count,
                confidence=f"{avg_confidence:.2f}",
            )

            return OCRResult(
                text=full_text,
                confidence=avg_confidence,
                language="+".join(self.languages),
                word_count=word_count,
                char_count=char_count,
            )

        except Exception as e:
            self.logger.error("EasyOCR failed", error=str(e))
            raise RuntimeError(f"EasyOCR failed: {e}")

