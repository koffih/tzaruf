"""PDF converter - handles PDF operations."""

import shutil
import time
from pathlib import Path

import fitz  # PyMuPDF
import structlog

from tzaruf.core.converter import ConverterStrategy
from tzaruf.core.models import ConversionResult, ForgeConfig

logger = structlog.get_logger(__name__)


class PDFConverter(ConverterStrategy):
    """Converter for PDF files.

    Handles PDF-to-PDF operations including:
    - Compression
    - Optimization
    - Metadata extraction
    - Page counting

    Examples:
        >>> converter = PDFConverter()
        >>> result = await converter.convert(
        ...     Path("input.pdf"),
        ...     Path("output.pdf"),
        ...     config
        ... )
    """

    def supports(self, mime_type: str) -> bool:
        """Check if this converter supports the MIME type."""
        return mime_type == "application/pdf"

    async def convert(
        self,
        input_path: Path,
        output_path: Path,
        config: ForgeConfig,
    ) -> ConversionResult:
        """Convert/process a PDF file.

        Args:
            input_path: Path to input PDF
            output_path: Path to output PDF
            config: Conversion configuration

        Returns:
            ConversionResult with details
        """
        start_time = time.time()

        try:
            self.validate_input(input_path)
            self.prepare_output_path(output_path)

            self.logger.info("Processing PDF", input=str(input_path))

            # Open PDF with PyMuPDF
            doc = fitz.open(str(input_path))

            try:
                pages = len(doc)
                self.logger.debug("PDF loaded", pages=pages)

                # Extract metadata
                metadata = doc.metadata or {}

                # Apply compression if requested
                if config.compression_level.value != "none":
                    self.logger.debug("Applying compression")
                    self._compress_pdf(doc, config)

                # Save processed PDF
                doc.save(
                    str(output_path),
                    garbage=4,  # Maximum garbage collection
                    deflate=True,  # Compress streams
                    clean=True,  # Clean up unused objects
                )

                duration = time.time() - start_time
                size_bytes = output_path.stat().st_size

                self.logger.info(
                    "PDF processed successfully",
                    pages=pages,
                    size_bytes=size_bytes,
                    duration=f"{duration:.2f}s",
                )

                return ConversionResult(
                    success=True,
                    input_path=input_path,
                    output_path=output_path,
                    input_format="application/pdf",
                    output_format="pdf",
                    pages=pages,
                    size_bytes=size_bytes,
                    duration_seconds=duration,
                    metadata=metadata,
                )

            finally:
                doc.close()

        except Exception as e:
            duration = time.time() - start_time
            self.logger.error("PDF conversion failed", error=str(e))

            return ConversionResult(
                success=False,
                input_path=input_path,
                input_format="application/pdf",
                duration_seconds=duration,
                error_message=str(e),
            )

    def _compress_pdf(self, doc: fitz.Document, config: ForgeConfig) -> None:
        """Apply compression to PDF images.

        Args:
            doc: PyMuPDF document
            config: Configuration with compression settings
        """
        for page_num in range(len(doc)):
            page = doc[page_num]

            # Get all images on the page
            image_list = page.get_images()

            for img_index, img in enumerate(image_list):
                xref = img[0]

                # Extract image
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]

                # Re-compress if it's a supported format
                if base_image["ext"] in ["png", "jpg", "jpeg"]:
                    from PIL import Image
                    import io

                    # Load image
                    img_obj = Image.open(io.BytesIO(image_bytes))

                    # Convert RGBA to RGB if needed
                    if img_obj.mode == "RGBA":
                        img_obj = img_obj.convert("RGB")

                    # Compress
                    output_buffer = io.BytesIO()
                    img_obj.save(
                        output_buffer,
                        format="JPEG",
                        quality=config.compression_quality,
                        optimize=True,
                    )

                    # Replace image in PDF
                    compressed_bytes = output_buffer.getvalue()
                    if len(compressed_bytes) < len(image_bytes):
                        doc.update_stream(xref, compressed_bytes)

