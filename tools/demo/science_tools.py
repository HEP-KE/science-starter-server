"""Demo science code: plain Python functions that become MCP tools.

Recipe for a tool (the HEP-KE MCP server standard):
- ``@validate_call`` + ``Annotated[..., Field(description=...)]`` arguments:
  the type hints, constraints and descriptions become the MCP input schema
- a docstring that says WHEN to use the tool (agents read it)
- write files to ``output_dir`` and return ``ok(message, files, **metadata)``
- pass data between tools as file paths (CSV here), never raw arrays
"""

from __future__ import annotations

import csv
import math
import random
from pathlib import Path
from typing import Annotated

from pydantic import Field, validate_call

from ..common import ArtifactResult, mpl, ok, resolve_outdir, save_fig

OutputDir = Annotated[str, Field(min_length=1, description="Directory where output files are written (created if needed).")]


@validate_call
def generate_random_points(
    output_dir: OutputDir,
    count: Annotated[int, Field(ge=1, le=1000, description="Number of points to generate (1-1000).")] = 30,
    seed: Annotated[int, Field(ge=0, le=1_000_000, description="Random seed; the same seed gives the same points.")] = 42,
) -> ArtifactResult:
    """Generate random (x, y) points in the unit square and save them as a CSV in output_dir.

    Use this tool when a workflow needs a small deterministic dataset for
    downstream analysis or visualization (for example plot_points).
    The CSV has columns index, x, y.
    """
    outdir = resolve_outdir(output_dir)
    csv_path = outdir / "random_points.csv"
    rng = random.Random(seed)

    xs, ys = [], []
    with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=("index", "x", "y"))
        writer.writeheader()
        for index in range(count):
            x, y = rng.random(), rng.random()
            xs.append(x)
            ys.append(y)
            writer.writerow({"index": index, "x": f"{x:.8f}", "y": f"{y:.8f}"})

    return ok("Generated random point CSV.", [csv_path], count=count, seed=seed,
              mean_x=round(sum(xs) / count, 6), mean_y=round(sum(ys) / count, 6))


@validate_call
def plot_sine_wave(
    output_dir: OutputDir,
    num_points: Annotated[int, Field(ge=2, le=1000, description="Number of samples over one period (2-1000).")] = 200,
) -> ArtifactResult:
    """Plot one period of sin(x) and save it as a PNG in output_dir.

    Use this tool when a workflow needs a simple generated plot artifact for
    downstream inspection or reporting.
    """
    outdir = resolve_outdir(output_dir)
    xs = [(2 * math.pi * index) / (num_points - 1) for index in range(num_points)]
    ys = [math.sin(x) for x in xs]

    plt = mpl()
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(xs, ys, linewidth=2)
    ax.set_title("Sine wave")
    ax.set_xlabel("x")
    ax.set_ylabel("sin(x)")
    ax.grid(True, alpha=0.3)
    plot_path = save_fig(fig, outdir, "sine_wave")

    return ok("Generated sine wave plot.", [plot_path], num_points=num_points)


@validate_call
def plot_points(
    csv_path: Annotated[str, Field(min_length=1, description="CSV with x and y columns, e.g. the file written by generate_random_points.")],
    output_dir: OutputDir,
) -> ArtifactResult:
    """Scatter-plot the x, y columns of a CSV file and save it as a PNG in output_dir.

    Use this tool after generate_random_points (or any tool that writes an
    x, y CSV) to visualise the points. It takes the CSV path, not the numbers:
    tools pass data to each other as files.
    """
    path = Path(csv_path).expanduser()
    if not path.is_file():
        raise ValueError(f"No such CSV file: {csv_path}")
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows or not {"x", "y"} <= set(rows[0]):
        raise ValueError(f"{csv_path} needs x and y columns")
    xs = [float(r["x"]) for r in rows]
    ys = [float(r["y"]) for r in rows]

    outdir = resolve_outdir(output_dir)
    plt = mpl()
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.scatter(xs, ys, s=15)
    ax.set_title(f"{len(xs)} points from {path.name}")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.grid(True, alpha=0.3)
    plot_path = save_fig(fig, outdir, f"{path.stem}_scatter")

    return ok(f"Plotted {len(xs)} points.", [plot_path], n_points=len(xs), source=str(path))
