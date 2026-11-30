---
name: random-points-scatter
description: Recipe - generate a reproducible random-point dataset, check that it is reproducible and roughly uniform, and scatter-plot it
---

# Reproducible random points -> scatter plot

Use when the user wants a small synthetic (x, y) dataset and a figure of it,
or wants to see how tools chain through files.

## Steps
1. `generate_random_points(output_dir, count=N, seed=S)` with the user's N
   (1-1000, default 30) and seed S (default 42). Keep `files[0]` (the CSV).
2. Reproducibility check (optional, cheap): call it again with the same seed
   into a second directory, e.g. `<output_dir>/repeat`; `mean_x` and `mean_y`
   must be identical. A different seed gives different means.
3. Sanity check: points are uniform in [0, 1) x [0, 1), so `mean_x` and
   `mean_y` should be 0.5 within about 0.29 / sqrt(N) (1 sigma).
4. `plot_points(csv_path=<CSV from step 1>, output_dir)` -> `<stem>_scatter.png`.

## Report
N, seed, `mean_x`, `mean_y` (and whether they are within ~2 sigma of 0.5),
the CSV path and the PNG path.

## Pitfalls
- `generate_random_points` always writes `random_points.csv`; use a separate
  `output_dir` per run if you want to keep several datasets.
- `plot_points` needs a CSV with `x` and `y` columns.
