"""Excel spreadsheet converter - cross-platform implementation."""

import time
from pathlib import Path
from typing import Optional

import structlog
from openpyxl import load_workbook
from openpyxl.styles import Font
from weasyprint import HTML

from tzaruf.core.converter import ConverterStrategy
from tzaruf.core.models import ConversionResult, ForgeConfig

logger = structlog.get_logger(__name__)


class ExcelConverter(ConverterStrategy):
    """Cross-platform Excel to PDF converter.

    Uses openpyxl for reading Excel files and WeasyPrint for
    rendering to PDF. No Microsoft Office required!

    Examples:
        >>> converter = ExcelConverter()
        >>> result = await converter.convert(
        ...     Path("data.xlsx"),
        ...     Path("output.pdf"),
        ...     config
        ... )
    """

    def supports(self, mime_type: str) -> bool:
        """Check if this converter supports the MIME type."""
        return mime_type in [
            "application/vnd.ms-excel",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ]

    async def convert(
        self,
        input_path: Path,
        output_path: Path,
        config: ForgeConfig,
    ) -> ConversionResult:
        """Convert Excel spreadsheet to PDF.

        Args:
            input_path: Path to Excel file (.xls or .xlsx)
            output_path: Path to output PDF
            config: Conversion configuration

        Returns:
            ConversionResult with details
        """
        start_time = time.time()

        try:
            self.validate_input(input_path)
            self.prepare_output_path(output_path)

            self.logger.info("Converting Excel spreadsheet", input=str(input_path))

            # Load workbook
            wb = load_workbook(str(input_path), data_only=True)

            # Convert all sheets to HTML
            html_content = self._workbook_to_html(wb)

            # Convert HTML to PDF
            HTML(string=html_content).write_pdf(str(output_path))

            duration = time.time() - start_time
            size_bytes = output_path.stat().st_size

            # Count sheets as "pages"
            pages = len(wb.sheetnames)

            self.logger.info(
                "Excel conversion successful",
                sheets=pages,
                size_bytes=size_bytes,
                duration=f"{duration:.2f}s",
            )

            return ConversionResult(
                success=True,
                input_path=input_path,
                output_path=output_path,
                input_format="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                output_format="pdf",
                pages=pages,
                size_bytes=size_bytes,
                duration_seconds=duration,
                metadata={"sheets": wb.sheetnames},
            )

        except Exception as e:
            duration = time.time() - start_time
            self.logger.error("Excel conversion failed", error=str(e))

            return ConversionResult(
                success=False,
                input_path=input_path,
                input_format="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                duration_seconds=duration,
                error_message=str(e),
            )

    def _workbook_to_html(self, wb) -> str:
        """Convert Excel workbook to HTML.

        Args:
            wb: openpyxl Workbook

        Returns:
            HTML string
        """
        sheets_html = []

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]

            # Convert sheet to HTML table
            table_html = f'<h2>{sheet_name}</h2>\n<table>\n'

            # Iterate through rows
            for row_idx, row in enumerate(ws.iter_rows(values_only=False), 1):
                table_html += "  <tr>\n"

                for cell in row:
                    # Determine if header (first row or bold)
                    is_header = (row_idx == 1) or (
                        cell.font and cell.font.bold
                    )
                    tag = "th" if is_header else "td"

                    # Get cell value
                    value = cell.value if cell.value is not None else ""

                    # Build cell HTML
                    style_parts = []

                    # Background color
                    if cell.fill and cell.fill.start_color:
                        bg_color = cell.fill.start_color.rgb
                        if bg_color and bg_color != "00000000":
                            style_parts.append(f"background-color: #{bg_color[2:]};")

                    # Font color
                    if cell.font and cell.font.color:
                        font_color = cell.font.color.rgb
                        if font_color and font_color != "00000000":
                            style_parts.append(f"color: #{font_color[2:]};")

                    # Bold
                    if cell.font and cell.font.bold:
                        style_parts.append("font-weight: bold;")

                    # Alignment
                    if cell.alignment:
                        if cell.alignment.horizontal:
                            style_parts.append(f"text-align: {cell.alignment.horizontal};")

                    style = " ".join(style_parts)
                    style_attr = f' style="{style}"' if style else ""

                    table_html += f"    <{tag}{style_attr}>{value}</{tag}>\n"

                table_html += "  </tr>\n"

            table_html += "</table>\n"
            sheets_html.append(table_html)

        # Wrap in complete HTML
        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        @page {{
            size: A4 landscape;
            margin: 1.5cm;
        }}
        body {{
            font-family: Arial, sans-serif;
            font-size: 10pt;
        }}
        h2 {{
            font-size: 14pt;
            font-weight: bold;
            margin-top: 1.5em;
            margin-bottom: 0.5em;
            page-break-before: always;
        }}
        h2:first-of-type {{
            page-break-before: auto;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin-bottom: 2em;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 6px 8px;
            text-align: left;
            vertical-align: top;
        }}
        th {{
            background-color: #f2f2f2;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    {"".join(sheets_html)}
</body>
</html>"""

