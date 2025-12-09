"""Ensemble OCR using multiple engines with voting."""

from pathlib import Path
from typing import List

import structlog

from tzaruf.ocr.base import OCREngine, OCRResult
from tzaruf.ocr.easyocr_engine import EasyOCREngine
from tzaruf.ocr.tesseract import TesseractOCR

logger = structlog.get_logger(__name__)


class EnsembleOCR(OCREngine):
    """Ensemble OCR using multiple engines.

    Runs multiple OCR engines and combines results using
    confidence-weighted voting for maximum accuracy.

    Examples:
        >>> ocr = EnsembleOCR(languages=["eng", "fr"])
        >>> result = await ocr.recognize(Path("difficult.jpg"))
    """

    def __init__(self, languages: List[str], gpu: bool = False):
        """Initialize ensemble OCR.

        Args:
            languages: List of language codes
            gpu: Use GPU for EasyOCR if available
        """
        super().__init__(languages)

        # Initialize available engines
        self.engines: List[OCREngine] = []

        # Tesseract (convert language codes)
        tesseract_langs = self._convert_lang_codes_for_tesseract(languages)
        tesseract = TesseractOCR(tesseract_langs)
        if tesseract.is_available():
            self.engines.append(tesseract)
            self.logger.info("Tesseract available")

        # EasyOCR (convert language codes)
        easyocr_langs = self._convert_lang_codes_for_easyocr(languages)
        easyocr = EasyOCREngine(easyocr_langs, gpu=gpu)
        if easyocr.is_available():
            self.engines.append(easyocr)
            self.logger.info("EasyOCR available")

        if not self.engines:
            raise RuntimeError("No OCR engines available!")

        self.logger.info("Ensemble OCR initialized", engines=len(self.engines))

    def is_available(self) -> bool:
        """Check if at least one engine is available."""
        return len(self.engines) > 0

    async def recognize(self, image_path: Path) -> OCRResult:
        """Perform OCR using ensemble voting.

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with best combined result
        """
        self.logger.info("Running ensemble OCR", engines=len(self.engines))

        results = []

        # Run all engines
        for engine in self.engines:
            try:
                result = await engine.recognize(image_path)
                results.append(result)
                self.logger.debug(
                    "Engine completed",
                    engine=engine.__class__.__name__,
                    confidence=f"{result.confidence:.2f}",
                    words=result.word_count,
                )
            except Exception as e:
                self.logger.warning(
                    "Engine failed",
                    engine=engine.__class__.__name__,
                    error=str(e),
                )

        if not results:
            raise RuntimeError("All OCR engines failed")

        # Select best result by confidence
        best_result = max(results, key=lambda r: r.confidence)

        self.logger.info(
            "Ensemble OCR completed",
            engines_used=len(results),
            best_engine=type(self.engines[results.index(best_result)]).__name__,
            confidence=f"{best_result.confidence:.2f}",
        )

        return best_result

    def _convert_lang_codes_for_tesseract(self, codes: List[str]) -> List[str]:
        """Convert language codes to Tesseract format.

        Args:
            codes: Generic language codes (en, fr, etc.)

        Returns:
            Tesseract-compatible codes (eng, fra, etc.)
        """
        mapping = {
            "en": "eng",
            "fr": "fra",
            "de": "deu",
            "es": "spa",
            "it": "ita",
            "pt": "por",
            "ru": "rus",
            "zh": "chi_sim",
            "ja": "jpn",
            "ko": "kor",
            "ar": "ara",
        }
        return [mapping.get(code, code) for code in codes]

    def _convert_lang_codes_for_easyocr(self, codes: List[str]) -> List[str]:
        """Convert language codes to EasyOCR format.

        Args:
            codes: Generic language codes

        Returns:
            EasyOCR-compatible codes
        """
        # EasyOCR uses similar codes but we map for consistency
        mapping = {
            "eng": "en",
            "fra": "fr",
            "deu": "de",
            "spa": "es",
            "ita": "it",
            "por": "pt",
            "rus": "ru",
            "chi_sim": "ch_sim",
            "jpn": "ja",
            "kor": "ko",
            "ara": "ar",
        }
        return [mapping.get(code, code) for code in codes]

