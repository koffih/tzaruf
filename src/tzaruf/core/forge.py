"""Main Forge class - the primary interface for Tzaruf."""

import asyncio
from pathlib import Path
from typing import List, Optional, Union

import structlog

from tzaruf.core.merger import PDFMerger
from tzaruf.core.models import ConversionResult, ForgeConfig, MergeResult
from tzaruf.core.pipeline import ConversionPipeline

logger = structlog.get_logger(__name__)


class Forge:
    """Main entry point for document conversion and merging operations.

    The Forge class provides a high-level API for all Tzaruf operations,
    including document conversion, OCR, and PDF merging.

    Examples:
        >>> forge = Forge()
        >>> result = forge.convert("document.docx", "output.pdf")
        >>>
        >>> # With custom configuration
        >>> config = ForgeConfig(ocr_engine=OCREngine.EASYOCR)
        >>> forge = Forge(config=config)
        >>> result = forge.convert("scan.png", "text.pdf", ocr=True)
        >>>
        >>> # Merge multiple documents
        >>> result = forge.merge(
        ...     ["doc1.pdf", "report.docx", "data.xlsx"],
        ...     output="final.pdf"
        ... )
    """

    def __init__(self, config: Optional[ForgeConfig] = None) -> None:
        """Initialize the Forge.

        Args:
            config: Optional configuration. If not provided, uses defaults.
        """
        self.config = config or ForgeConfig()
        self.logger = logger.bind(component="Forge")
        self.pipeline = ConversionPipeline(config=self.config)
        self.merger = PDFMerger(config=self.config)

        self.logger.info("Forge initialized", config=self.config.model_dump())

    def convert(
        self,
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        *,
        ocr: bool = False,
        input_format: Optional[str] = None,
    ) -> ConversionResult:
        """Convert a document synchronously.

        This is a convenience wrapper around convert_async for synchronous usage.

        Args:
            input_path: Path to input file
            output_path: Path to output file
            ocr: Whether to apply OCR (for images/scanned PDFs)
            input_format: Optional explicit input format (MIME type)

        Returns:
            ConversionResult with conversion details

        Examples:
            >>> forge = Forge()
            >>> result = forge.convert("report.docx", "report.pdf")
            >>> print(f"Success: {result.success}, Pages: {result.pages}")
        """
        return asyncio.run(
            self.convert_async(
                input_path=input_path,
                output_path=output_path,
                ocr=ocr,
                input_format=input_format,
            )
        )

    async def convert_async(
        self,
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        *,
        ocr: bool = False,
        input_format: Optional[str] = None,
    ) -> ConversionResult:
        """Convert a document asynchronously.

        Args:
            input_path: Path to input file
            output_path: Path to output file
            ocr: Whether to apply OCR (for images/scanned PDFs)
            input_format: Optional explicit input format (MIME type)

        Returns:
            ConversionResult with conversion details

        Examples:
            >>> forge = Forge()
            >>> result = await forge.convert_async("scan.jpg", "text.pdf", ocr=True)
        """
        input_path = Path(input_path)
        output_path = Path(output_path)

        self.logger.info(
            "Starting conversion",
            input=str(input_path),
            output=str(output_path),
            ocr=ocr,
        )

        # Update config for OCR if requested
        if ocr:
            # This will be used by image/PDF converters
            pass

        result = await self.pipeline.process(
            input_path=input_path,
            output_path=output_path,
            input_format=input_format,
        )

        return result

    def merge(
        self,
        input_files: List[Union[str, Path]],
        output: Union[str, Path],
        *,
        convert_non_pdfs: bool = True,
        ocr_images: bool = False,
        password: Optional[str] = None,
    ) -> MergeResult:
        """Merge multiple documents into a single PDF synchronously.

        This method handles mixed document types by converting them to PDF
        first if needed, then merging.

        Args:
            input_files: List of file paths to merge
            output: Output PDF path
            convert_non_pdfs: Auto-convert non-PDF files to PDF
            ocr_images: Apply OCR to image files
            password: Password for encrypted PDFs

        Returns:
            MergeResult with merge details

        Examples:
            >>> forge = Forge()
            >>> result = forge.merge(
            ...     ["intro.docx", "data.xlsx", "chart.png", "outro.pdf"],
            ...     output="complete.pdf",
            ...     ocr_images=True
            ... )
        """
        return asyncio.run(
            self.merge_async(
                input_files=input_files,
                output=output,
                convert_non_pdfs=convert_non_pdfs,
                ocr_images=ocr_images,
                password=password,
            )
        )

    async def merge_async(
        self,
        input_files: List[Union[str, Path]],
        output: Union[str, Path],
        *,
        convert_non_pdfs: bool = True,
        ocr_images: bool = False,
        password: Optional[str] = None,
    ) -> MergeResult:
        """Merge multiple documents into a single PDF asynchronously.

        Args:
            input_files: List of file paths to merge
            output: Output PDF path
            convert_non_pdfs: Auto-convert non-PDF files to PDF
            ocr_images: Apply OCR to image files
            password: Password for encrypted PDFs

        Returns:
            MergeResult with merge details
        """
        input_paths = [Path(f) for f in input_files]
        output_path = Path(output)

        self.logger.info(
            "Starting merge operation",
            file_count=len(input_paths),
            output=str(output_path),
        )

        if not convert_non_pdfs:
            # Direct PDF merge
            return await self.merger.merge(
                input_files=input_paths,
                output_path=output_path,
                password=password,
            )

        # Convert non-PDFs first
        pdf_files: List[Path] = []
        temp_dir = output_path.parent / ".tzaruf_temp"
        temp_dir.mkdir(exist_ok=True)

        try:
            for i, file_path in enumerate(input_paths):
                if file_path.suffix.lower() == ".pdf":
                    pdf_files.append(file_path)
                else:
                    # Convert to PDF
                    temp_pdf = temp_dir / f"converted_{i}_{file_path.stem}.pdf"
                    self.logger.debug("Converting to PDF", file=str(file_path))

                    result = await self.convert_async(
                        input_path=file_path,
                        output_path=temp_pdf,
                        ocr=ocr_images and file_path.suffix.lower() in [".jpg", ".jpeg", ".png", ".tiff"],
                    )

                    if result.success and result.output_path:
                        pdf_files.append(result.output_path)
                    else:
                        self.logger.warning("Failed to convert file", file=str(file_path))

            # Now merge all PDFs
            merge_result = await self.merger.merge(
                input_files=pdf_files,
                output_path=output_path,
                password=password,
            )

            return merge_result

        finally:
            # Cleanup temp files
            import shutil
            if temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)

    def batch_convert(
        self,
        input_dir: Union[str, Path],
        output_dir: Union[str, Path],
        *,
        output_format: str = "pdf",
        pattern: str = "*",
        recursive: bool = False,
    ) -> List[ConversionResult]:
        """Batch convert all files in a directory.

        Args:
            input_dir: Input directory path
            output_dir: Output directory path
            output_format: Output format extension (default: "pdf")
            pattern: Glob pattern for file matching (default: "*")
            recursive: Search recursively

        Returns:
            List of ConversionResults
        """
        return asyncio.run(
            self.batch_convert_async(
                input_dir=input_dir,
                output_dir=output_dir,
                output_format=output_format,
                pattern=pattern,
                recursive=recursive,
            )
        )

    async def batch_convert_async(
        self,
        input_dir: Union[str, Path],
        output_dir: Union[str, Path],
        *,
        output_format: str = "pdf",
        pattern: str = "*",
        recursive: bool = False,
    ) -> List[ConversionResult]:
        """Batch convert all files in a directory asynchronously.

        Args:
            input_dir: Input directory path
            output_dir: Output directory path
            output_format: Output format extension (default: "pdf")
            pattern: Glob pattern for file matching (default: "*")
            recursive: Search recursively

        Returns:
            List of ConversionResults
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Find all matching files
        if recursive:
            files = list(input_path.rglob(pattern))
        else:
            files = list(input_path.glob(pattern))

        files = [f for f in files if f.is_file()]

        self.logger.info("Starting batch conversion", file_count=len(files))

        # Process files in parallel (respecting max_workers config)
        semaphore = asyncio.Semaphore(self.config.parallel_workers)

        async def convert_with_semaphore(file: Path) -> ConversionResult:
            async with semaphore:
                output_file = output_path / f"{file.stem}.{output_format}"
                return await self.convert_async(file, output_file)

        results = await asyncio.gather(
            *[convert_with_semaphore(f) for f in files],
            return_exceptions=True
        )

        # Convert exceptions to failed results
        final_results: List[ConversionResult] = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                final_results.append(
                    ConversionResult(
                        success=False,
                        input_path=files[i],
                        error_message=str(result),
                    )
                )
            else:
                final_results.append(result)

        success_count = sum(1 for r in final_results if r.success)
        self.logger.info(
            "Batch conversion completed",
            total=len(final_results),
            success=success_count,
            failed=len(final_results) - success_count,
        )

        return final_results

