"""Document format converters for Tzaruf."""

from tzaruf.converters.pdf import PDFConverter
from tzaruf.converters.word import WordConverter
from tzaruf.converters.excel import ExcelConverter
from tzaruf.converters.image import ImageConverter

# Register converters with factory
from tzaruf.core.converter import ConverterFactory

# PDF
ConverterFactory.register("application/pdf", PDFConverter)

# Word
ConverterFactory.register("application/msword", WordConverter)
ConverterFactory.register(
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    WordConverter
)

# Excel
ConverterFactory.register("application/vnd.ms-excel", ExcelConverter)
ConverterFactory.register(
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ExcelConverter
)

# Images
ConverterFactory.register("image/jpeg", ImageConverter)
ConverterFactory.register("image/png", ImageConverter)
ConverterFactory.register("image/tiff", ImageConverter)
ConverterFactory.register("image/bmp", ImageConverter)
ConverterFactory.register("image/gif", ImageConverter)
ConverterFactory.register("image/webp", ImageConverter)

__all__ = ["PDFConverter", "WordConverter", "ExcelConverter", "ImageConverter"]

