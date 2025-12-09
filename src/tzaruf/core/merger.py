"""PDF merging functionality."""

import time
from pathlib import Path
from typing import List, Optional

import structlog
from PyPDF2 import PdfMerger as PyPDF2Merger
from PyPDF2 import PdfReader

from tzaruf.core.models import ForgeConfig, MergeResult

logger = structlog.get_logger(__name__)


class PDFMerger:
    """High-level PDF merging service.

    Handles merging multiple PDF files into a single document,
    with support for encrypted PDFs and error handling.

    Examples:
        >>> merger = PDFMerger()
        >>> result = await merger.merge(
        ...     [Path("doc1.pdf"), Path("doc2.pdf")],
        ...     Path("merged.pdf")
        ... )
    """

    def __init__(self, config: Optional[ForgeConfig] = None) -> None:
        """Initialize PDF merger.

        Args:
            config: Configuration options
        """
        self.config = config or ForgeConfig()
        self.logger = logger.bind(component="PDFMerger")

    async def merge(
        self,
        input_files: List[Path],
        output_path: Path,
        *,
        password: Optional[str] = None,
    ) -> MergeResult:
        """Merge multiple PDF files into one.

        Args:
            input_files: List of PDF file paths to merge
            output_path: Path for merged output PDF
            password: Optional password for encrypted PDFs

        Returns:
            MergeResult with merge details

        Raises:
            ValueError: If input_files is empty or contains non-PDFs
            RuntimeError: If merge operation fails
        """
        start_time = time.time()

        if not input_files:
            raise ValueError("No input files provided")

        self.logger.info("Starting PDF merge", file_count=len(input_files))

        merger = PyPDF2Merger()
        failed_files: List[Path] = []
        warnings: List[str] = []
        total_pages = 0

        try:
            for pdf_path in input_files:
                try:
                    if not pdf_path.exists():
                        self.logger.warning("File not found", path=str(pdf_path))
                        failed_files.append(pdf_path)
                        warnings.append(f"File not found: {pdf_path}")
                        continue

                    # Try to open and check if encrypted
                    reader = PdfReader(str(pdf_path))

                    if reader.is_encrypted:
                        if not self.config.allow_encrypted_pdfs:
                            self.logger.warning("Encrypted PDF not allowed", path=str(pdf_path))
                            failed_files.append(pdf_path)
                            warnings.append(f"Encrypted PDF not allowed: {pdf_path}")
                            continue

                        # Try to decrypt
                        decrypt_password = password or ""
                        if reader.decrypt(decrypt_password):
                            self.logger.info("Decrypted PDF", path=str(pdf_path))
                            merger.append(reader)
                            total_pages += len(reader.pages)
                        else:
                            self.logger.error("Failed to decrypt PDF", path=str(pdf_path))
                            failed_files.append(pdf_path)
                            warnings.append(f"Failed to decrypt: {pdf_path}")
                            continue
                    else:
                        # Not encrypted, append directly
                        merger.append(str(pdf_path))
                        total_pages += len(reader.pages)

                    self.logger.debug("Added PDF to merge", path=str(pdf_path), pages=len(reader.pages))

                except Exception as e:
                    self.logger.error("Failed to process PDF", path=str(pdf_path), error=str(e))
                    failed_files.append(pdf_path)
                    warnings.append(f"Failed to process {pdf_path}: {str(e)}")

            if len(merger.pages) == 0:
                raise RuntimeError("No valid PDF pages to merge")

            # Write merged PDF
            output_path.parent.mkdir(parents=True, exist_ok=True)
            merger.write(str(output_path))
            merger.close()

            duration = time.time() - start_time
            size_bytes = output_path.stat().st_size if output_path.exists() else 0

            success = len(failed_files) < len(input_files)

            self.logger.info(
                "PDF merge completed",
                success=success,
                total_files=len(input_files),
                failed_files=len(failed_files),
                total_pages=total_pages,
                duration=f"{duration:.2f}s",
            )

            return MergeResult(
                success=success,
                input_files=input_files,
                output_path=output_path if success else None,
                total_pages=total_pages,
                file_count=len(input_files) - len(failed_files),
                size_bytes=size_bytes,
                duration_seconds=duration,
                failed_files=failed_files,
                warnings=warnings,
            )

        except Exception as e:
            duration = time.time() - start_time
            self.logger.error("PDF merge failed", error=str(e), duration=f"{duration:.2f}s")

            return MergeResult(
                success=False,
                input_files=input_files,
                file_count=0,
                duration_seconds=duration,
                failed_files=input_files,
                error_message=str(e),
                warnings=warnings,
            )
        finally:
            # Ensure merger is closed
            try:
                merger.close()
            except:
                pass

