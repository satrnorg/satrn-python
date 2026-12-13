"""Read the public SATRN dashboard API."""

from .client import Client, SATRNError

__version__ = "0.1.0"
__all__ = ["Client", "SATRNError"]
