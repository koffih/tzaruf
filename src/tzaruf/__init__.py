"""
Tzaruf - Professional-Grade Document Conversion & PDF Merging Service

Tzaruf (צרוף - Hebrew for "forge/refine") provides a comprehensive solution for
document conversion, OCR, and PDF operations.
"""

from tzaruf.core.forge import Forge
from tzaruf.core.models import ConversionResult, ForgeConfig

__version__ = "0.1.0"
__all__ = ["Forge", "ForgeConfig", "ConversionResult"]

