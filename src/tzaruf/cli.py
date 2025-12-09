#!/usr/bin/env python3
"""Command-line interface for Tzaruf."""

import sys
from pathlib import Path
from typing import Optional

import structlog

from tzaruf import Forge, ForgeConfig
from tzaruf.core.models import OCREngine
from tzaruf.utils.logger import configure_logging

logger = structlog.get_logger(__name__)


def main() -> int:
    """Main CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Tzaruf - Professional Document Conversion & PDF Merging",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert Word to PDF
  tzaruf convert document.docx output.pdf

  # Convert with OCR
  tzaruf convert scan.jpg output.pdf --ocr

  # Merge multiple documents
  tzaruf merge doc1.pdf doc2.docx chart.png -o merged.pdf

  # Batch convert directory
  tzaruf batch /path/to/docs /path/to/output --format pdf

For more information, visit: https://github.com/tzaruf/tzaruf
        """,
    )

    parser.add_argument("--version", action="version", version="Tzaruf 0.1.0")
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Enable verbose logging"
    )
    parser.add_argument(
        "--json-logs", action="store_true", help="Output JSON logs"
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Convert command
    convert_parser = subparsers.add_parser(
        "convert", help="Convert a document to another format"
    )
    convert_parser.add_argument("input", type=Path, help="Input file path")
    convert_parser.add_argument("output", type=Path, help="Output file path")
    convert_parser.add_argument(
        "--ocr", action="store_true", help="Apply OCR to images"
    )
    convert_parser.add_argument(
        "--ocr-engine",
        choices=["tesseract", "easyocr", "ensemble"],
        default="tesseract",
        help="OCR engine to use",
    )
    convert_parser.add_argument(
        "--ocr-lang",
        action="append",
        default=[],
        help="OCR language(s) (can be specified multiple times)",
    )
    convert_parser.add_argument(
        "--quality", type=int, default=85, help="Compression quality (1-100)"
    )

    # Merge command
    merge_parser = subparsers.add_parser(
        "merge", help="Merge multiple documents into one PDF"
    )
    merge_parser.add_argument(
        "inputs", nargs="+", type=Path, help="Input file paths"
    )
    merge_parser.add_argument(
        "-o", "--output", type=Path, required=True, help="Output PDF path"
    )
    merge_parser.add_argument(
        "--ocr-images", action="store_true", help="Apply OCR to image files"
    )
    merge_parser.add_argument(
        "--password", type=str, help="Password for encrypted PDFs"
    )

    # Batch command
    batch_parser = subparsers.add_parser(
        "batch", help="Batch convert all files in a directory"
    )
    batch_parser.add_argument("input_dir", type=Path, help="Input directory")
    batch_parser.add_argument("output_dir", type=Path, help="Output directory")
    batch_parser.add_argument(
        "--format", default="pdf", help="Output format (default: pdf)"
    )
    batch_parser.add_argument(
        "--recursive", "-r", action="store_true", help="Process subdirectories"
    )
    batch_parser.add_argument(
        "--pattern", default="*", help="File pattern to match (default: *)"
    )
    batch_parser.add_argument(
        "--workers", type=int, default=4, help="Number of parallel workers"
    )

    args = parser.parse_args()

    # Configure logging
    log_level = "DEBUG" if args.verbose else "INFO"
    configure_logging(level=log_level, json_logs=args.json_logs)

    logger.info("Tzaruf CLI starting", command=args.command)

    if not args.command:
        parser.print_help()
        return 0

    try:
        if args.command == "convert":
            return handle_convert(args)
        elif args.command == "merge":
            return handle_merge(args)
        elif args.command == "batch":
            return handle_batch(args)
        else:
            parser.print_help()
            return 1

    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        return 130
    except Exception as e:
        logger.error("Command failed", error=str(e), exc_info=True)
        return 1


def handle_convert(args) -> int:
    """Handle convert command."""
    logger.info("Converting document", input=str(args.input), output=str(args.output))

    # Build config
    ocr_engine_map = {
        "tesseract": OCREngine.TESSERACT,
        "easyocr": OCREngine.EASYOCR,
        "ensemble": OCREngine.ENSEMBLE,
    }

    ocr_langs = args.ocr_lang if args.ocr_lang else ["eng"]

    config = ForgeConfig(
        ocr_engine=ocr_engine_map[args.ocr_engine],
        ocr_languages=ocr_langs,
        compression_quality=args.quality,
    )

    forge = Forge(config=config)

    result = forge.convert(
        input_path=args.input, output_path=args.output, ocr=args.ocr
    )

    if result.success:
        logger.info(
            "Conversion successful",
            output=str(result.output_path),
            pages=result.pages,
            duration=f"{result.duration_seconds:.2f}s",
        )
        print(f"✅ Converted successfully: {result.output_path}")
        print(f"   Pages: {result.pages}")
        print(f"   Duration: {result.duration_seconds:.2f}s")
        if result.ocr_applied:
            print(f"   OCR Confidence: {result.ocr_confidence:.2f}")
        return 0
    else:
        logger.error("Conversion failed", error=result.error_message)
        print(f"❌ Conversion failed: {result.error_message}")
        return 1


def handle_merge(args) -> int:
    """Handle merge command."""
    logger.info(
        "Merging documents", files=len(args.inputs), output=str(args.output)
    )

    forge = Forge()

    result = forge.merge(
        input_files=args.inputs,
        output=args.output,
        ocr_images=args.ocr_images,
        password=args.password,
    )

    if result.success:
        logger.info(
            "Merge successful",
            output=str(result.output_path),
            pages=result.total_pages,
            duration=f"{result.duration_seconds:.2f}s",
        )
        print(f"✅ Merged successfully: {result.output_path}")
        print(f"   Total Pages: {result.total_pages}")
        print(f"   Files Merged: {result.file_count}")
        print(f"   Duration: {result.duration_seconds:.2f}s")
        if result.failed_files:
            print(f"   ⚠️  Failed Files: {len(result.failed_files)}")
        return 0
    else:
        logger.error("Merge failed", error=result.error_message)
        print(f"❌ Merge failed: {result.error_message}")
        return 1


def handle_batch(args) -> int:
    """Handle batch command."""
    logger.info(
        "Batch converting",
        input_dir=str(args.input_dir),
        output_dir=str(args.output_dir),
    )

    config = ForgeConfig(parallel_workers=args.workers)
    forge = Forge(config=config)

    results = forge.batch_convert(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        output_format=args.format,
        pattern=args.pattern,
        recursive=args.recursive,
    )

    success_count = sum(1 for r in results if r.success)
    failed_count = len(results) - success_count

    logger.info(
        "Batch conversion completed",
        total=len(results),
        success=success_count,
        failed=failed_count,
    )

    print(f"\n✅ Batch conversion completed")
    print(f"   Total Files: {len(results)}")
    print(f"   Successful: {success_count}")
    print(f"   Failed: {failed_count}")

    if failed_count > 0:
        print(f"\n❌ Failed conversions:")
        for result in results:
            if not result.success:
                print(f"   - {result.input_path}: {result.error_message}")

    return 0 if failed_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

