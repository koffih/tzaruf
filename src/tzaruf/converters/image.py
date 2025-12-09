"""Image converter with OCR support."""

import time
from pathlib import Path

import img2pdf
import structlog
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from tzaruf.core.converter import ConverterStrategy
from tzaruf.core.models import ConversionResult, ForgeConfig, OCREngine as OCREngineEnum
from tzaruf.ocr.ensemble import EnsembleOCR
from tzaruf.ocr.easyocr_engine import EasyOCREngine
from tzaruf.ocr.tesseract import TesseractOCR

logger = structlog.get_logger(__name__)


class ImageConverter(ConverterStrategy):
    """Converter for images to PDF with optional OCR.

    Supports multiple image formats and can create searchable
    PDFs using OCR.

    Examples:
        >>> converter = ImageConverter()
        >>> # Simple image to PDF
        >>> result = await converter.convert(
        ...     Path("photo.jpg"),
        ...     Path("output.pdf"),
        ...     config
        ... )
        >>>
        >>> # With OCR
        >>> config = ForgeConfig(ocr_engine=OCREngineEnum.TESSERACT)
        >>> result = await converter.convert(
        ...     Path("scan.jpg"),
        ...     Path("searchable.pdf"),
        ...     config
        ... )
    """

    def supports(self, mime_type: str) -> bool:
        """Check if this converter supports the MIME type."""
        return mime_type.startswith("image/")

    async def convert(
        self,
        input_path: Path,
        output_path: Path,
        config: ForgeConfig,
    ) -> ConversionResult:
        """Convert image to PDF.

        Args:
            input_path: Path to image file
            output_path: Path to output PDF
            config: Conversion configuration

        Returns:
            ConversionResult with details
        """
        start_time = time.time()

        try:
            self.validate_input(input_path)
            self.prepare_output_path(output_path)

            self.logger.info("Converting image to PDF", input=str(input_path))

            # Check if OCR is needed (based on config)
            # For now, we'll do OCR if an OCR engine is specified
            do_ocr = config.ocr_engine != OCREngineEnum.TESSERACT or True  # Always available

            if do_ocr:
                result = await self._convert_with_ocr(input_path, output_path, config)
            else:
                result = await self._convert_simple(input_path, output_path, config)

            result.duration_seconds = time.time() - start_time
            return result

        except Exception as e:
            duration = time.time() - start_time
            self.logger.error("Image conversion failed", error=str(e))

            return ConversionResult(
                success=False,
                input_path=input_path,
                input_format="image/*",
                duration_seconds=duration,
                error_message=str(e),
            )

    async def _convert_simple(
        self,
        input_path: Path,
        output_path: Path,
        config: ForgeConfig,
    ) -> ConversionResult:
        """Simple image to PDF conversion without OCR.

        Args:
            input_path: Path to image
            output_path: Path to output PDF
            config: Configuration

        Returns:
            ConversionResult
        """
        self.logger.debug("Simple image conversion (no OCR)")

        # Open and optimize image
        image = Image.open(input_path)

        # Convert RGBA to RGB if needed
        if image.mode == "RGBA":
            # Create white background
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[3])  # Use alpha channel as mask
            image = background
        elif image.mode not in ["RGB", "L"]:
            image = image.convert("RGB")

        # Resize if too large (for compression)
        max_dimension = 3000  # Reasonable limit
        if max(image.size) > max_dimension:
            ratio = max_dimension / max(image.size)
            new_size = tuple(int(dim * ratio) for dim in image.size)
            image = image.resize(new_size, Image.LANCZOS)

        # Save as PDF using img2pdf for better quality
        with open(str(output_path), "wb") as f:
            # Save to temp file first
            temp_image_path = output_path.parent / f"temp_{input_path.name}"
            image.save(temp_image_path, "JPEG", quality=config.compression_quality, optimize=True)

            # Convert to PDF
            pdf_bytes = img2pdf.convert(str(temp_image_path))
            f.write(pdf_bytes)

            # Cleanup temp
            temp_image_path.unlink()

        size_bytes = output_path.stat().st_size

        return ConversionResult(
            success=True,
            input_path=input_path,
            output_path=output_path,
            input_format="image/*",
            output_format="pdf",
            pages=1,
            size_bytes=size_bytes,
            ocr_applied=False,
        )

    async def _convert_with_ocr(
        self,
        input_path: Path,
        output_path: Path,
        config: ForgeConfig,
    ) -> ConversionResult:
        """Convert image to searchable PDF with OCR.

        Args:
            input_path: Path to image
            output_path: Path to output PDF
            config: Configuration with OCR settings

        Returns:
            ConversionResult with OCR details
        """
        self.logger.info("Converting image with OCR", engine=config.ocr_engine.value)

        # Get OCR engine
        ocr_engine = self._get_ocr_engine(config)

        if not ocr_engine.is_available():
            self.logger.warning("OCR engine not available, falling back to simple conversion")
            return await self._convert_simple(input_path, output_path, config)

        # Perform OCR
        ocr_result = await ocr_engine.recognize(input_path)

        self.logger.info(
            "OCR completed",
            words=ocr_result.word_count,
            confidence=f"{ocr_result.confidence:.2f}",
        )

        # Create searchable PDF with invisible text layer
        image = Image.open(input_path)

        # Get image dimensions
        img_width, img_height = image.size

        # Create PDF with ReportLab
        c = canvas.Canvas(str(output_path), pagesize=A4)

        # Scale image to fit A4
        a4_width, a4_height = A4
        scale = min(a4_width / img_width, a4_height / img_height)
        scaled_width = img_width * scale
        scaled_height = img_height * scale

        # Draw image
        c.drawImage(
            str(input_path),
            0,
            a4_height - scaled_height,
            width=scaled_width,
            height=scaled_height,
        )

        # Add invisible text layer for searchability
        c.setFillColorRGB(1, 1, 1, alpha=0)  # Transparent text
        c.setFont("Helvetica", 12)

        # Place text (simplified - in production, would use bounding boxes)
        text_y = a4_height - 50
        for line in ocr_result.text.split("\n"):
            if line.strip():
                c.drawString(50, text_y, line)
                text_y -= 15

        c.save()

        size_bytes = output_path.stat().st_size

        return ConversionResult(
            success=True,
            input_path=input_path,
            output_path=output_path,
            input_format="image/*",
            output_format="pdf",
            pages=1,
            size_bytes=size_bytes,
            ocr_applied=True,
            ocr_confidence=ocr_result.confidence,
            ocr_text_length=ocr_result.char_count,
        )

    def _get_ocr_engine(self, config: ForgeConfig):
        """Get appropriate OCR engine based on configuration.

        Args:
            config: Forge configuration

        Returns:
            OCR engine instance
        """
        if config.ocr_engine == OCREngineEnum.TESSERACT:
            return TesseractOCR(languages=config.ocr_languages)
        elif config.ocr_engine == OCREngineEnum.EASYOCR:
            return EasyOCREngine(languages=config.ocr_languages)
        elif config.ocr_engine == OCREngineEnum.ENSEMBLE:
            return EnsembleOCR(languages=config.ocr_languages)
        else:
            # Default to Tesseract
            return TesseractOCR(languages=config.ocr_languages)

