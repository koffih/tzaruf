"""Unit tests for converter factory and base classes."""

import pytest
from pathlib import Path

from tzaruf.core.converter import ConverterFactory, ConverterStrategy
from tzaruf.core.models import ForgeConfig
from tzaruf.converters import PDFConverter, WordConverter, ExcelConverter, ImageConverter


class TestConverterFactory:
    """Tests for ConverterFactory."""

    def test_factory_registration(self):
        """Test that converters are properly registered."""
        # PDF should be registered
        assert ConverterFactory.supports("application/pdf")

        # Word formats should be registered
        assert ConverterFactory.supports("application/msword")
        assert ConverterFactory.supports(
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )

        # Images should be registered
        assert ConverterFactory.supports("image/jpeg")
        assert ConverterFactory.supports("image/png")

    def test_factory_get_converter(self):
        """Test getting converter instances."""
        # PDF converter
        pdf_converter = ConverterFactory.get_converter("application/pdf")
        assert isinstance(pdf_converter, PDFConverter)

        # Word converter
        word_converter = ConverterFactory.get_converter(
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        assert isinstance(word_converter, WordConverter)

        # Image converter
        image_converter = ConverterFactory.get_converter("image/jpeg")
        assert isinstance(image_converter, ImageConverter)

    def test_factory_unsupported_type(self):
        """Test handling of unsupported MIME types."""
        with pytest.raises(ValueError, match="No converter registered"):
            ConverterFactory.get_converter("application/unknown")

    def test_factory_supported_types(self):
        """Test getting list of supported types."""
        supported = ConverterFactory.get_supported_types()
        assert isinstance(supported, list)
        assert len(supported) > 0
        assert "application/pdf" in supported


class TestPDFConverter:
    """Tests for PDFConverter."""

    def test_pdf_converter_initialization(self):
        """Test PDFConverter initialization."""
        converter = PDFConverter()
        assert converter.config is not None

    def test_pdf_converter_supports(self):
        """Test MIME type support check."""
        converter = PDFConverter()
        assert converter.supports("application/pdf")
        assert not converter.supports("image/jpeg")

    def test_pdf_converter_validation(self):
        """Test input validation."""
        converter = PDFConverter()

        # Non-existent file
        with pytest.raises(FileNotFoundError):
            converter.validate_input(Path("/nonexistent/file.pdf"))


class TestImageConverter:
    """Tests for ImageConverter."""

    def test_image_converter_supports(self):
        """Test image MIME type support."""
        converter = ImageConverter()
        assert converter.supports("image/jpeg")
        assert converter.supports("image/png")
        assert converter.supports("image/tiff")
        assert not converter.supports("application/pdf")


class TestWordConverter:
    """Tests for WordConverter."""

    def test_word_converter_supports(self):
        """Test Word MIME type support."""
        converter = WordConverter()
        assert converter.supports("application/msword")
        assert converter.supports(
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
        assert not converter.supports("application/pdf")

