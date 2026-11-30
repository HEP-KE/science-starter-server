"""Science tests for the demo tool family: call each tool with small inputs
and check the numbers and files it produces."""

import csv
import os

import pytest
from pydantic import ValidationError

os.environ.setdefault("MPLBACKEND", "Agg")

from tools.common import ArtifactResult  # noqa: E402
from tools.demo import generate_random_points, plot_points, plot_sine_wave  # noqa: E402


def _rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_random_points_csv(tmp_path):
    r = generate_random_points(str(tmp_path), count=50, seed=7)
    assert isinstance(r, ArtifactResult) and r.status == "success"
    rows = _rows(r.files[0])
    assert len(rows) == 50 and list(rows[0]) == ["index", "x", "y"]
    xs = [float(row["x"]) for row in rows]
    assert all(0 <= x < 1 for x in xs)
    assert r.metadata["mean_x"] == pytest.approx(sum(xs) / 50, abs=1e-6)
    assert abs(r.metadata["mean_x"] - 0.5) < 0.15  # uniform: sigma = 0.29/sqrt(50) ~ 0.04


def test_random_points_are_reproducible(tmp_path):
    a = generate_random_points(str(tmp_path / "a"), count=20, seed=1)
    b = generate_random_points(str(tmp_path / "b"), count=20, seed=1)
    c = generate_random_points(str(tmp_path / "c"), count=20, seed=2)
    assert _rows(a.files[0]) == _rows(b.files[0])
    assert _rows(a.files[0]) != _rows(c.files[0])


def test_arguments_are_validated(tmp_path):
    with pytest.raises(ValidationError):
        generate_random_points(str(tmp_path), count=0)
    with pytest.raises(ValidationError):
        plot_sine_wave(str(tmp_path), num_points=1)


def test_plot_sine_wave_writes_png(tmp_path):
    r = plot_sine_wave(str(tmp_path), num_points=50)
    assert r.files[0].endswith("sine_wave.png")
    with open(r.files[0], "rb") as fh:
        assert fh.read(8) == b"\x89PNG\r\n\x1a\n"
    assert r.metadata == {"num_points": 50}


def test_points_chain_into_scatter_plot(tmp_path):
    points = generate_random_points(str(tmp_path), count=10, seed=3)
    r = plot_points(points.files[0], str(tmp_path))
    assert r.files[0].endswith("random_points_scatter.png")
    assert r.metadata["n_points"] == 10
    with open(r.files[0], "rb") as fh:
        assert fh.read(4) == b"\x89PNG"


def test_plot_points_rejects_bad_input(tmp_path):
    with pytest.raises(ValueError):
        plot_points(str(tmp_path / "missing.csv"), str(tmp_path))
    bad = tmp_path / "bad.csv"
    bad.write_text("a,b\n1,2\n")
    with pytest.raises(ValueError):
        plot_points(str(bad), str(tmp_path))
