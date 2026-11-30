"""Demo tool family. Only the names in __all__ become MCP tools; helper
functions stay private."""

from .science_tools import generate_random_points, plot_points, plot_sine_wave

__all__ = ["generate_random_points", "plot_sine_wave", "plot_points"]
