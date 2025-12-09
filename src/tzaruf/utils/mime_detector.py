"""MIME type detection using magic bytes."""

from pathlib import Path
from typing import Optional

import filetype
import magic
import structlog

logger = structlog.get_logger(__name__)


class MimeDetector:
    """Detect file MIME types using magic bytes (not just extensions).

    Uses multiple detection methods for accuracy:
    1. python-magic (libmagic) - Most accurate
    2. filetype library - Fast and reliable
    3. Extension fallback - Last resort

    Examples:
        >>> detector = MimeDetector()
        >>> mime_type = detector.detect(Path("document.pdf"))
        >>> print(mime_type)  # "application/pdf"
    """

    # Extension to MIME type mapping (fallback)
    EXTENSION_MAP = {
        # Documents
        ".pdf": "application/pdf",
        ".doc": "application/msword",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".xls": "application/vnd.ms-excel",
        ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".ppt": "application/vnd.ms-powerpoint",
        ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        ".odt": "application/vnd.oasis.opendocument.text",
        ".ods": "application/vnd.oasis.opendocument.spreadsheet",
        ".odp": "application/vnd.oasis.opendocument.presentation",
        # E-books
        ".epub": "application/epub+zip",
        ".mobi": "application/x-mobipocket-ebook",
        # Text
        ".txt": "text/plain",
        ".rtf": "text/rtf",
        ".md": "text/markdown",
        ".csv": "text/csv",
        # Web
        ".html": "text/html",
        ".htm": "text/html",
        ".xml": "application/xml",
        ".json": "application/json",
        # Images
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".bmp": "image/bmp",
        ".tiff": "image/tiff",
        ".tif": "image/tiff",
        ".webp": "image/webp",
        ".svg": "image/svg+xml",
    }

    def __init__(self) -> None:
        """Initialize MIME detector."""
        self.logger = logger.bind(component="MimeDetector")

    def detect(self, file_path: Path) -> str:
        """Detect MIME type of a file.

        Args:
            file_path: Path to file

        Returns:
            MIME type string

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If MIME type cannot be determined
        """
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Method 1: Try python-magic (most accurate)
        try:
            mime_type = magic.from_file(str(file_path), mime=True)
            if mime_type and mime_type != "application/octet-stream":
                self.logger.debug(
                    "Detected MIME type (magic)",
                    file=str(file_path),
                    mime_type=mime_type,
                )
                return mime_type
        except Exception as e:
            self.logger.debug(
                "Magic detection failed",
                file=str(file_path),
                error=str(e),
            )

        # Method 2: Try filetype library
        try:
            kind = filetype.guess(str(file_path))
            if kind is not None:
                self.logger.debug(
                    "Detected MIME type (filetype)",
                    file=str(file_path),
                    mime_type=kind.mime,
                )
                return kind.mime
        except Exception as e:
            self.logger.debug(
                "Filetype detection failed",
                file=str(file_path),
                error=str(e),
            )

        # Method 3: Fallback to extension
        extension = file_path.suffix.lower()
        if extension in self.EXTENSION_MAP:
            mime_type = self.EXTENSION_MAP[extension]
            self.logger.debug(
                "Detected MIME type (extension)",
                file=str(file_path),
                extension=extension,
                mime_type=mime_type,
            )
            return mime_type

        # Give up
        raise ValueError(f"Cannot determine MIME type for: {file_path}")

    def is_pdf(self, file_path: Path) -> bool:
        """Check if file is a PDF.

        Args:
            file_path: Path to file

        Returns:
            True if PDF, False otherwise
        """
        try:
            return self.detect(file_path) == "application/pdf"
        except:
            return False

    def is_image(self, file_path: Path) -> bool:
        """Check if file is an image.

        Args:
            file_path: Path to file

        Returns:
            True if image, False otherwise
        """
        try:
            mime_type = self.detect(file_path)
            return mime_type.startswith("image/")
        except:
            return False

    def is_document(self, file_path: Path) -> bool:
        """Check if file is a document (Word, Excel, etc.).

        Args:
            file_path: Path to file

        Returns:
            True if document, False otherwise
        """
        try:
            mime_type = self.detect(file_path)
            return any(
                x in mime_type
                for x in [
                    "msword",
                    "ms-excel",
                    "ms-powerpoint",
                    "openxmlformats",
                    "opendocument",
                ]
            )
        except:
            return False

