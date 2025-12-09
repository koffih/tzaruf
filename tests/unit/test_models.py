"""Unit tests for data models."""

import pytest
from datetime import datetime
from pathlib import Path

from tzaruf.core.models import (
    ConversionResult,
    ForgeConfig,
    MergeResult,
    OCREngine,
    CompressionLevel,
)


class TestConversionResult:
    """Tests for ConversionResult model."""

    def test_conversion_result_creation(self):
        """Test creating a ConversionResult."""
        result = ConversionResult(
            success=True,
            input_path=Path("input.pdf"),
            output_path=Path("output.pdf"),
            pages=10,
        )

        assert result.success is True
        assert result.pages == 10
        assert isinstance(result.timestamp, datetime)

    def test_conversion_result_serialization(self):
        """Test ConversionResult serialization."""
        result = ConversionResult(
            success=True,
            input_path=Path("input.pdf"),
            output_path=Path("output.pdf"),
        )

        result_dict = result.model_dump()
        assert "success" in result_dict
        assert "input_path" in result_dict
        assert "timestamp" in result_dict

    def test_conversion_result_with_error(self):
        """Test ConversionResult with error."""
        result = ConversionResult(
            success=False,
            input_path=Path("input.pdf"),
            error_message="Conversion failed",
        )

        assert result.success is False
        assert result.error_message == "Conversion failed"
        assert result.output_path is None


class TestMergeResult:
    """Tests for MergeResult model."""

    def test_merge_result_creation(self):
        """Test creating a MergeResult."""
        result = MergeResult(
            success=True,
            input_files=[Path("doc1.pdf"), Path("doc2.pdf")],
            output_path=Path("merged.pdf"),
            total_pages=20,
            file_count=2,
        )

        assert result.success is True
        assert result.file_count == 2
        assert result.total_pages == 20

    def test_merge_result_with_failures(self):
        """Test MergeResult with some failed files."""
        result = MergeResult(
            success=True,
            input_files=[Path("doc1.pdf"), Path("doc2.pdf"), Path("doc3.pdf")],
            output_path=Path("merged.pdf"),
            total_pages=10,
            file_count=2,
            failed_files=[Path("doc3.pdf")],
            warnings=["doc3.pdf could not be processed"],
        )

        assert result.success is True
        assert len(result.failed_files) == 1
        assert len(result.warnings) == 1


class TestForgeConfig:
    """Tests for ForgeConfig model."""

    def test_config_defaults(self):
        """Test default configuration values."""
        config = ForgeConfig()

        assert config.ocr_engine == OCREngine.TESSERACT
        assert config.ocr_languages == ["eng"]
        assert config.compression_level == CompressionLevel.MEDIUM
        assert config.compression_quality == 85
        assert config.dpi == 300

    def test_config_custom_values(self):
        """Test custom configuration values."""
        config = ForgeConfig(
            ocr_engine=OCREngine.EASYOCR,
            ocr_languages=["en", "fr"],
            compression_quality=90,
            dpi=600,
            parallel_workers=8,
        )

        assert config.ocr_engine == OCREngine.EASYOCR
        assert "en" in config.ocr_languages
        assert config.compression_quality == 90
        assert config.dpi == 600
        assert config.parallel_workers == 8

    def test_config_validation_quality(self):
        """Test compression quality validation."""
        # Valid values
        config = ForgeConfig(compression_quality=1)
        assert config.compression_quality == 1

        config = ForgeConfig(compression_quality=100)
        assert config.compression_quality == 100

        # Invalid values
        with pytest.raises(Exception):  # Pydantic validation error
            ForgeConfig(compression_quality=0)

        with pytest.raises(Exception):
            ForgeConfig(compression_quality=101)

    def test_config_validation_languages(self):
        """Test language validation."""
        # Valid
        config = ForgeConfig(ocr_languages=["eng"])
        assert len(config.ocr_languages) == 1

        # Invalid (empty list)
        with pytest.raises(Exception):
            ForgeConfig(ocr_languages=[])

    def test_config_confidence_threshold(self):
        """Test OCR confidence threshold validation."""
        # Valid values
        config = ForgeConfig(ocr_confidence_threshold=0.5)
        assert config.ocr_confidence_threshold == 0.5

        # Invalid values
        with pytest.raises(Exception):
            ForgeConfig(ocr_confidence_threshold=1.5)

        with pytest.raises(Exception):
            ForgeConfig(ocr_confidence_threshold=-0.1)

