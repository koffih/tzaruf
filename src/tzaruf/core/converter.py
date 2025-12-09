"""Abstract base class for document converters using Strategy pattern."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Optional, Type

import structlog

from tzaruf.core.models import ConversionResult, ForgeConfig

logger = structlog.get_logger(__name__)


class ConverterStrategy(ABC):
    """Abstract base class for document converters.

    Each converter implements the strategy pattern to handle
    specific document format conversions.

    Examples:
        >>> class PDFConverter(ConverterStrategy):
        ...     def convert(self, input_path, output_path, config):
        ...         # Conversion logic here
        ...         pass
    """

    def __init__(self, config: Optional[ForgeConfig] = None) -> None:
        """Initialize converter with configuration.

        Args:
            config: Forge configuration options
        """
        self.config = config or ForgeConfig()
        self.logger = logger.bind(converter=self.__class__.__name__)

    @abstractmethod
    async def convert(
        self, input_path: Path, output_path: Path, config: ForgeConfig
    ) -> ConversionResult:
        """Convert a document from input to output format.

        Args:
            input_path: Path to input file
            output_path: Path to output file
            config: Conversion configuration

        Returns:
            ConversionResult with conversion details

        Raises:
            FileNotFoundError: If input file doesn't exist
            ValueError: If file format is not supported
            RuntimeError: If conversion fails
        """
        pass

    @abstractmethod
    def supports(self, mime_type: str) -> bool:
        """Check if this converter supports the given MIME type.

        Args:
            mime_type: MIME type to check

        Returns:
            True if supported, False otherwise
        """
        pass

    def validate_input(self, input_path: Path) -> None:
        """Validate input file exists and is readable.

        Args:
            input_path: Path to input file

        Raises:
            FileNotFoundError: If file doesn't exist
            PermissionError: If file is not readable
        """
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")

        if not input_path.is_file():
            raise ValueError(f"Input path is not a file: {input_path}")

        if not input_path.stat().st_size:
            raise ValueError(f"Input file is empty: {input_path}")

        # Check file size
        size_mb = input_path.stat().st_size / (1024 * 1024)
        if size_mb > self.config.max_file_size_mb:
            raise ValueError(
                f"File too large: {size_mb:.2f}MB (max: {self.config.max_file_size_mb}MB)"
            )

    def prepare_output_path(self, output_path: Path) -> None:
        """Prepare output directory and validate output path.

        Args:
            output_path: Path to output file
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)


class ConverterFactory:
    """Factory for creating appropriate converters based on file type.

    Uses the Factory pattern to instantiate the correct converter
    for a given MIME type.

    Examples:
        >>> factory = ConverterFactory()
        >>> factory.register("application/pdf", PDFConverter)
        >>> converter = factory.get_converter("application/pdf")
    """

    _converters: Dict[str, Type[ConverterStrategy]] = {}

    @classmethod
    def register(cls, mime_type: str, converter_class: Type[ConverterStrategy]) -> None:
        """Register a converter for a MIME type.

        Args:
            mime_type: MIME type to handle
            converter_class: Converter class to instantiate
        """
        logger.debug("Registering converter", mime_type=mime_type, converter=converter_class.__name__)
        cls._converters[mime_type] = converter_class

    @classmethod
    def get_converter(
        cls, mime_type: str, config: Optional[ForgeConfig] = None
    ) -> ConverterStrategy:
        """Get converter instance for MIME type.

        Args:
            mime_type: MIME type to convert
            config: Optional configuration

        Returns:
            Converter instance

        Raises:
            ValueError: If no converter is registered for the MIME type
        """
        if mime_type not in cls._converters:
            raise ValueError(f"No converter registered for MIME type: {mime_type}")

        converter_class = cls._converters[mime_type]
        return converter_class(config=config)

    @classmethod
    def get_supported_types(cls) -> list[str]:
        """Get list of supported MIME types.

        Returns:
            List of supported MIME types
        """
        return list(cls._converters.keys())

    @classmethod
    def supports(cls, mime_type: str) -> bool:
        """Check if a MIME type is supported.

        Args:
            mime_type: MIME type to check

        Returns:
            True if supported, False otherwise
        """
        return mime_type in cls._converters

