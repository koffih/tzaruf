#!/usr/bin/env python3
"""
Basic usage examples for Tzaruf.

This script demonstrates the most common use cases.
"""

from pathlib import Path
from tzaruf import Forge, ForgeConfig
from tzaruf.core.models import OCREngine


def example_1_simple_conversion():
    """Example 1: Simple document conversion."""
    print("\n=== Example 1: Simple Conversion ===")

    forge = Forge()

    # Convert Word to PDF
    result = forge.convert(
        input_path="documents/report.docx",
        output_path="output/report.pdf"
    )

    print(f"Success: {result.success}")
    print(f"Pages: {result.pages}")
    print(f"Duration: {result.duration_seconds:.2f}s")


def example_2_ocr_conversion():
    """Example 2: Image to PDF with OCR."""
    print("\n=== Example 2: OCR Conversion ===")

    # Configure with EasyOCR for better accuracy
    config = ForgeConfig(
        ocr_engine=OCREngine.EASYOCR,
        ocr_languages=["en", "fr"],
    )

    forge = Forge(config=config)

    result = forge.convert(
        input_path="images/scanned_document.jpg",
        output_path="output/searchable.pdf",
        ocr=True
    )

    print(f"Success: {result.success}")
    print(f"OCR Applied: {result.ocr_applied}")
    print(f"OCR Confidence: {result.ocr_confidence:.2f}")
    print(f"Text Length: {result.ocr_text_length} characters")


def example_3_merge_documents():
    """Example 3: Merge multiple documents."""
    print("\n=== Example 3: Merge Multiple Documents ===")

    forge = Forge()

    # Merge different file types into one PDF
    result = forge.merge(
        input_files=[
            "documents/intro.docx",
            "documents/data.xlsx",
            "images/chart.png",
            "documents/conclusion.pdf",
        ],
        output="output/complete_report.pdf",
        ocr_images=True  # Apply OCR to images
    )

    print(f"Success: {result.success}")
    print(f"Total Pages: {result.total_pages}")
    print(f"Files Merged: {result.file_count}")
    print(f"Duration: {result.duration_seconds:.2f}s")


def example_4_batch_conversion():
    """Example 4: Batch convert all files in a directory."""
    print("\n=== Example 4: Batch Conversion ===")

    forge = Forge()

    results = forge.batch_convert(
        input_dir="documents/to_convert",
        output_dir="output/batch",
        output_format="pdf",
        recursive=True
    )

    success_count = sum(1 for r in results if r.success)
    print(f"Total Files: {len(results)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {len(results) - success_count}")


def example_5_custom_configuration():
    """Example 5: Advanced configuration."""
    print("\n=== Example 5: Custom Configuration ===")

    config = ForgeConfig(
        # OCR Settings
        ocr_engine=OCREngine.ENSEMBLE,  # Use multiple engines for best accuracy
        ocr_languages=["eng", "fra", "deu"],
        ocr_confidence_threshold=0.8,

        # Compression Settings
        compression_quality=90,  # High quality
        dpi=600,  # High resolution

        # Processing Settings
        max_file_size_mb=200,
        parallel_workers=8,

        # Advanced Options
        extract_tables=True,
        preserve_metadata=True,
    )

    forge = Forge(config=config)

    result = forge.convert(
        input_path="documents/complex_document.pdf",
        output_path="output/optimized.pdf"
    )

    print(f"Success: {result.success}")
    print(f"Configuration applied with {config.parallel_workers} workers")


def main():
    """Run all examples."""
    print("=" * 60)
    print("Tzaruf - Basic Usage Examples")
    print("=" * 60)

    # Note: These examples assume files exist in the specified paths
    # In a real scenario, you would check for file existence first

    try:
        example_1_simple_conversion()
    except Exception as e:
        print(f"Example 1 failed: {e}")

    try:
        example_2_ocr_conversion()
    except Exception as e:
        print(f"Example 2 failed: {e}")

    try:
        example_3_merge_documents()
    except Exception as e:
        print(f"Example 3 failed: {e}")

    try:
        example_4_batch_conversion()
    except Exception as e:
        print(f"Example 4 failed: {e}")

    try:
        example_5_custom_configuration()
    except Exception as e:
        print(f"Example 5 failed: {e}")

    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()

