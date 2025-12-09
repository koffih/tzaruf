"""Unit tests for Forge class."""

import pytest
from pathlib import Path

from tzaruf import Forge, ForgeConfig
from tzaruf.core.models import OCREngine


class TestForge:
    """Tests for the main Forge class."""

    def test_forge_initialization(self):
        """Test that Forge initializes with default config."""
        forge = Forge()
        assert forge.config is not None
        assert isinstance(forge.config, ForgeConfig)

    def test_forge_with_custom_config(self):
        """Test Forge with custom configuration."""
        config = ForgeConfig(
            ocr_engine=OCREngine.EASYOCR,
            ocr_languages=["en", "fr"],
            compression_quality=90,
        )
        forge = Forge(config=config)
        assert forge.config.ocr_engine == OCREngine.EASYOCR
        assert "en" in forge.config.ocr_languages
        assert forge.config.compression_quality == 90

    def test_forge_config_validation(self):
        """Test configuration validation."""
        # Valid config
        config = ForgeConfig(compression_quality=85)
        assert config.compression_quality == 85

        # Invalid quality (should raise validation error)
        with pytest.raises(Exception):  # Pydantic validation error
            ForgeConfig(compression_quality=101)

    def test_forge_config_defaults(self):
        """Test default configuration values."""
        config = ForgeConfig()
        assert config.ocr_engine == OCREngine.TESSERACT
        assert config.ocr_languages == ["eng"]
        assert config.compression_quality == 85
        assert config.dpi == 300
        assert config.max_file_size_mb == 100
        assert config.parallel_workers == 4


class TestForgeConfig:
    """Tests for ForgeConfig model."""

    def test_config_immutability(self):
        """Test that config can be created and modified."""
        config = ForgeConfig()
        original_quality = config.compression_quality

        # Create new config with different value
        new_config = ForgeConfig(compression_quality=75)
        assert new_config.compression_quality == 75
        assert config.compression_quality == original_quality

    def test_config_serialization(self):
        """Test config serialization to dict/JSON."""
        config = ForgeConfig(
            ocr_engine=OCREngine.TESSERACT,
            compression_quality=80,
        )
        config_dict = config.model_dump()

        assert "ocr_engine" in config_dict
        assert "compression_quality" in config_dict
        assert config_dict["compression_quality"] == 80

    def test_config_language_validation(self):
        """Test language list validation."""
        # Valid
        config = ForgeConfig(ocr_languages=["en", "fr"])
        assert len(config.ocr_languages) == 2

        # Empty list should raise error
        with pytest.raises(Exception):
            ForgeConfig(ocr_languages=[])

