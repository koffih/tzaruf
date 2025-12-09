"""Word document converter - cross-platform implementation."""

import time
from pathlib import Path
from typing import Optional

import mammoth
import structlog
from docx import Document
from weasyprint import HTML

from tzaruf.core.converter import ConverterStrategy
from tzaruf.core.models import ConversionResult, ForgeConfig

logger = structlog.get_logger(__name__)


class WordConverter(ConverterStrategy):
    """Cross-platform Word to PDF converter.

    Uses python-docx and mammoth for reading Word documents,
    and WeasyPrint for rendering to PDF. No Microsoft Office required!

    Examples:
        >>> converter = WordConverter()
        >>> result = await converter.convert(
        ...     Path("document.docx"),
        ...     Path("output.pdf"),
        ...     config
        ... )
    """

    def supports(self, mime_type: str) -> bool:
        """Check if this converter supports the MIME type."""
        return mime_type in [
            "application/msword",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ]

    async def convert(
        self,
        input_path: Path,
        output_path: Path,
        config: ForgeConfig,
    ) -> ConversionResult:
        """Convert Word document to PDF.

        Args:
            input_path: Path to Word file (.doc or .docx)
            output_path: Path to output PDF
            config: Conversion configuration

        Returns:
            ConversionResult with details
        """
        start_time = time.time()

        try:
            self.validate_input(input_path)
            self.prepare_output_path(output_path)

            self.logger.info("Converting Word document", input=str(input_path))

            # Extract page count and metadata first
            try:
                doc = Document(str(input_path))
                pages = self._estimate_pages(doc)
                metadata = self._extract_metadata(doc)
            except Exception as e:
                self.logger.warning("Could not extract metadata", error=str(e))
                pages = None
                metadata = {}

            # Convert to HTML using mammoth (better rendering)
            with open(str(input_path), "rb") as docx_file:
                result = mammoth.convert_to_html(docx_file)
                html_content = result.value
                warnings = result.messages

            if warnings:
                self.logger.debug("Conversion warnings", count=len(warnings))

            # Add basic HTML structure and styling
            full_html = self._wrap_html(html_content)

            # Convert HTML to PDF using WeasyPrint
            HTML(string=full_html).write_pdf(str(output_path))

            duration = time.time() - start_time
            size_bytes = output_path.stat().st_size

            self.logger.info(
                "Word conversion successful",
                pages=pages,
                size_bytes=size_bytes,
                duration=f"{duration:.2f}s",
            )

            return ConversionResult(
                success=True,
                input_path=input_path,
                output_path=output_path,
                input_format="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                output_format="pdf",
                pages=pages,
                size_bytes=size_bytes,
                duration_seconds=duration,
                metadata=metadata,
                warnings=[str(w) for w in warnings] if warnings else [],
            )

        except Exception as e:
            duration = time.time() - start_time
            self.logger.error("Word conversion failed", error=str(e))

            return ConversionResult(
                success=False,
                input_path=input_path,
                input_format="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                duration_seconds=duration,
                error_message=str(e),
            )

    def _estimate_pages(self, doc: Document) -> Optional[int]:
        """Estimate number of pages based on content.

        Args:
            doc: python-docx Document

        Returns:
            Estimated page count or None
        """
        try:
            # Rough estimation: ~500 words per page
            total_words = sum(len(para.text.split()) for para in doc.paragraphs)
            pages = max(1, total_words // 500)
            return pages
        except:
            return None

    def _extract_metadata(self, doc: Document) -> dict:
        """Extract document metadata.

        Args:
            doc: python-docx Document

        Returns:
            Dictionary of metadata
        """
        try:
            core_props = doc.core_properties
            return {
                "title": core_props.title,
                "author": core_props.author,
                "subject": core_props.subject,
                "keywords": core_props.keywords,
                "created": core_props.created.isoformat() if core_props.created else None,
                "modified": core_props.modified.isoformat() if core_props.modified else None,
            }
        except:
            return {}

    def _wrap_html(self, content: str) -> str:
        """Wrap HTML content with proper structure and CSS.

        Args:
            content: HTML content from mammoth

        Returns:
            Complete HTML document
        """
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        @page {{
            size: A4;
            margin: 2.5cm;
        }}
        body {{
            font-family: 'Times New Roman', Times, serif;
            font-size: 12pt;
            line-height: 1.5;
            color: #000;
        }}
        h1, h2, h3, h4, h5, h6 {{
            font-weight: bold;
            margin-top: 1em;
            margin-bottom: 0.5em;
        }}
        p {{
            margin-bottom: 0.5em;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 1em 0;
        }}
        table, th, td {{
            border: 1px solid #000;
        }}
        th, td {{
            padding: 0.5em;
            text-align: left;
        }}
        img {{
            max-width: 100%;
            height: auto;
        }}
    </style>
</head>
<body>
    {content}
</body>
</html>"""

