"""Core data models and configuration for Tzaruf."""

from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class OutputFormat(str, Enum):
    """Supported output formats."""

    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    HTML = "html"
    MD = "markdown"


class OCREngine(str, Enum):
    """Available OCR engines."""

    TESSERACT = "tesseract"
    EASYOCR = "easyocr"
    PADDLEOCR = "paddleocr"
    ENSEMBLE = "ensemble"  # Uses multiple engines and votes


class CompressionLevel(str, Enum):
    """PDF compression levels."""

    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    MAXIMUM = "maximum"


class ForgeConfig(BaseModel):
    """Configuration for the Forge engine.

    Examples:
        >>> config = ForgeConfig(
        ...     ocr_engine=OCREngine.EASYOCR,
        ...     ocr_languages=["en", "fr"],
        ...     compression_quality=85
        ... )
    """

    # OCR Configuration
    ocr_engine: OCREngine = Field(
        default=OCREngine.TESSERACT, description="OCR engine to use"
    )
    ocr_languages: List[str] = Field(
        default=["eng"], description="Languages for OCR (ISO 639-2 codes)"
    )
    ocr_confidence_threshold: float = Field(
        default=0.6,
        ge=0.0,
        le=1.0,
        description="Minimum confidence for OCR results (0.0-1.0)",
    )

    # Conversion Configuration
    compression_level: CompressionLevel = Field(
        default=CompressionLevel.MEDIUM, description="PDF compression level"
    )
    compression_quality: int = Field(
        default=85, ge=1, le=100, description="Image compression quality (1-100)"
    )
    dpi: int = Field(default=300, ge=72, le=600, description="DPI for image rendering")

    # Processing Configuration
    max_file_size_mb: int = Field(
        default=100, ge=1, description="Maximum file size to process (MB)"
    )
    parallel_workers: int = Field(
        default=4, ge=1, description="Number of parallel workers for batch processing"
    )
    timeout_seconds: int = Field(default=300, ge=1, description="Processing timeout")

    # Advanced Options
    preserve_metadata: bool = Field(
        default=True, description="Preserve document metadata"
    )
    extract_tables: bool = Field(
        default=False, description="Extract and preserve table structures"
    )
    extract_images: bool = Field(default=False, description="Extract embedded images")

    # Security
    allow_encrypted_pdfs: bool = Field(
        default=True, description="Allow processing encrypted PDFs"
    )
    sanitize_filenames: bool = Field(default=True, description="Sanitize output filenames")

    @field_validator("ocr_languages")
    @classmethod
    def validate_languages(cls, v: List[str]) -> List[str]:
        """Validate language codes."""
        if not v:
            raise ValueError("At least one language must be specified")
        return v


class ConversionResult(BaseModel):
    """Result of a document conversion operation.

    Examples:
        >>> result = ConversionResult(
        ...     success=True,
        ...     input_path=Path("input.docx"),
        ...     output_path=Path("output.pdf"),
        ...     pages=10
        ... )
    """

    success: bool = Field(description="Whether the conversion succeeded")
    input_path: Path = Field(description="Path to input file")
    output_path: Optional[Path] = Field(default=None, description="Path to output file")

    # Metadata
    input_format: str = Field(default="", description="Detected input format (MIME type)")
    output_format: str = Field(default="", description="Output format")
    pages: Optional[int] = Field(default=None, description="Number of pages")
    size_bytes: Optional[int] = Field(default=None, description="Output file size")

    # Performance
    duration_seconds: float = Field(default=0.0, description="Processing duration")
    timestamp: datetime = Field(default_factory=datetime.now, description="Conversion timestamp")

    # OCR Results (if applicable)
    ocr_applied: bool = Field(default=False, description="Whether OCR was applied")
    ocr_confidence: Optional[float] = Field(
        default=None, description="Average OCR confidence"
    )
    ocr_text_length: Optional[int] = Field(
        default=None, description="Length of extracted text"
    )

    # Error Information
    error_message: Optional[str] = Field(
        default=None, description="Error message if failed"
    )
    warnings: List[str] = Field(default_factory=list, description="Warning messages")

    # Additional metadata
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Additional conversion metadata"
    )

    class Config:
        """Pydantic configuration."""

        json_encoders = {
            Path: str,
            datetime: lambda v: v.isoformat(),
        }


class MergeResult(BaseModel):
    """Result of a PDF merge operation."""

    success: bool = Field(description="Whether the merge succeeded")
    input_files: List[Path] = Field(description="List of input files")
    output_path: Optional[Path] = Field(default=None, description="Path to merged PDF")

    total_pages: int = Field(default=0, description="Total pages in merged PDF")
    file_count: int = Field(default=0, description="Number of files merged")
    size_bytes: Optional[int] = Field(default=None, description="Output file size")

    duration_seconds: float = Field(default=0.0, description="Processing duration")
    timestamp: datetime = Field(default_factory=datetime.now)

    failed_files: List[Path] = Field(
        default_factory=list, description="Files that failed to merge"
    )
    error_message: Optional[str] = Field(default=None)
    warnings: List[str] = Field(default_factory=list)

    class Config:
        """Pydantic configuration."""

        json_encoders = {
            Path: str,
            datetime: lambda v: v.isoformat(),
        }


class ProgressEvent(BaseModel):
    """Progress event for long-running operations."""

    operation: str = Field(description="Operation name")
    progress: float = Field(ge=0.0, le=1.0, description="Progress (0.0-1.0)")
    current_step: str = Field(description="Current step description")
    elapsed_seconds: float = Field(default=0.0)
    estimated_remaining_seconds: Optional[float] = Field(default=None)

    class Config:
        """Pydantic configuration."""

        frozen = True  # Immutable


class DocumentMetadata(BaseModel):
    """Extracted document metadata."""

    title: Optional[str] = None
    author: Optional[str] = None
    subject: Optional[str] = None
    keywords: Optional[List[str]] = None
    creator: Optional[str] = None
    producer: Optional[str] = None
    creation_date: Optional[datetime] = None
    modification_date: Optional[datetime] = None
    page_count: Optional[int] = None
    file_size: Optional[int] = None

    class Config:
        """Pydantic configuration."""

        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }

