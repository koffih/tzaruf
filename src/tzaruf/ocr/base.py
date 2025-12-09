"""Base class for OCR engines."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import List

import structlog

logger = structlog.get_logger(__name__)


@dataclass
class OCRResult:
    """Result of OCR processing."""

    text: str
    confidence: float  # 0.0 to 1.0
    language: str
    word_count: int
    char_count: int


class OCREngine(ABC):
    """Abstract base class for OCR engines.

    All OCR engines must implement this interface.
    """

    def __init__(self, languages: List[str]):
        """Initialize OCR engine.

        Args:
            languages: List of language codes (ISO 639-2)
        """
        self.languages = languages
        self.logger = logger.bind(engine=self.__class__.__name__)

    @abstractmethod
    async def recognize(self, image_path: Path) -> OCRResult:
        """Perform OCR on an image.

        Args:
            image_path: Path to image file

        Returns:
            OCRResult with extracted text and metadata

        Raises:
            RuntimeError: If OCR fails
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if OCR engine is available on the system.

        Returns:
            True if engine is ready to use, False otherwise
        """
        pass

