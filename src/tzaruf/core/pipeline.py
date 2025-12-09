"""Conversion pipeline with preprocessing and validation."""

import time
from pathlib import Path
from typing import Callable, List, Optional

import structlog

from tzaruf.core.converter import ConverterFactory
from tzaruf.core.models import ConversionResult, ForgeConfig
from tzaruf.utils.mime_detector import MimeDetector

logger = structlog.get_logger(__name__)


class ConversionPipeline:
    """Pipeline for document conversion with preprocessing steps.

    Implements the Chain of Responsibility pattern for preprocessing
    and conversion steps.

    Examples:
        >>> pipeline = ConversionPipeline()
        >>> result = await pipeline.process(
        ...     Path("input.docx"),
        ...     Path("output.pdf")
        ... )
    """

    def __init__(self, config: Optional[ForgeConfig] = None) -> None:
        """Initialize conversion pipeline.

        Args:
            config: Configuration options
        """
        self.config = config or ForgeConfig()
        self.logger = logger.bind(component="ConversionPipeline")
        self.mime_detector = MimeDetector()
        self._preprocessors: List[Callable] = []
        self._postprocessors: List[Callable] = []

    def add_preprocessor(self, preprocessor: Callable) -> None:
        """Add a preprocessing step.

        Args:
            preprocessor: Callable that takes (Path, ForgeConfig) and returns Path
        """
        self._preprocessors.append(preprocessor)

    def add_postprocessor(self, postprocessor: Callable) -> None:
        """Add a postprocessing step.

        Args:
            postprocessor: Callable that takes (Path, ConversionResult) and returns ConversionResult
        """
        self._postprocessors.append(postprocessor)

    async def process(
        self,
        input_path: Path,
        output_path: Path,
        *,
        input_format: Optional[str] = None,
    ) -> ConversionResult:
        """Process a document through the conversion pipeline.

        Args:
            input_path: Path to input file
            output_path: Path to output file
            input_format: Optional explicit input format (MIME type)

        Returns:
            ConversionResult with details

        Raises:
            FileNotFoundError: If input file doesn't exist
            ValueError: If format is not supported
            RuntimeError: If conversion fails
        """
        start_time = time.time()

        try:
            self.logger.info(
                "Starting conversion pipeline",
                input=str(input_path),
                output=str(output_path),
            )

            # Step 1: Detect input format
            if not input_format:
                input_format = self.mime_detector.detect(input_path)
                self.logger.debug("Detected MIME type", mime_type=input_format)

            # Step 2: Run preprocessors
            processed_input = input_path
            for preprocessor in self._preprocessors:
                self.logger.debug("Running preprocessor", preprocessor=preprocessor.__name__)
                processed_input = await self._run_async(
                    preprocessor, processed_input, self.config
                )

            # Step 3: Get appropriate converter
            converter = ConverterFactory.get_converter(input_format, self.config)
            self.logger.info("Using converter", converter=converter.__class__.__name__)

            # Step 4: Perform conversion
            result = await converter.convert(processed_input, output_path, self.config)
            result.duration_seconds = time.time() - start_time

            # Step 5: Run postprocessors
            for postprocessor in self._postprocessors:
                self.logger.debug("Running postprocessor", postprocessor=postprocessor.__name__)
                result = await self._run_async(postprocessor, output_path, result)

            self.logger.info(
                "Conversion pipeline completed",
                success=result.success,
                duration=f"{result.duration_seconds:.2f}s",
            )

            return result

        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(
                "Conversion pipeline failed",
                error=str(e),
                duration=f"{duration:.2f}s",
            )

            return ConversionResult(
                success=False,
                input_path=input_path,
                input_format=input_format or "unknown",
                duration_seconds=duration,
                error_message=str(e),
            )

    async def _run_async(self, func: Callable, *args, **kwargs):
        """Run a function, handling both sync and async functions.

        Args:
            func: Function to run
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Function result
        """
        import asyncio
        import inspect

        if inspect.iscoroutinefunction(func):
            return await func(*args, **kwargs)
        else:
            # Run sync function in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, func, *args, **kwargs)

