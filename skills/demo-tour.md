---
name: demo-tour
description: One-minute tour of the starter server - list skills, generate a random-point CSV, scatter-plot it, plot a sine wave, and report the files
---

# Starter server tour (local, < 1 min)

Goal: call every tool once so a new user sees the whole loop
(skills -> compute tool writes a file -> plot tool reads that file).
Use one `output_dir`, e.g. `output/tour`.

## 1. Skills
`list_demo_skills()` lists the recipes on this server (this one, and
`random-points-scatter`). `load_demo_skill("<name>")` returns the full text.

## 2. Make data
`generate_random_points(output_dir="output/tour", count=30, seed=42)`
-> `random_points.csv` (columns index, x, y). Metadata has `count`, `seed`,
`mean_x`, `mean_y` (both near 0.5).

## 3. Plot that data
`plot_points(csv_path=<the CSV path from step 2>, output_dir="output/tour")`
-> `random_points_scatter.png`. Pass the path from `files[0]`, not the numbers.

## 4. A plot with no input
`plot_sine_wave(output_dir="output/tour", num_points=200)` -> `sine_wave.png`.

## Report
The three file paths, the point count and means, and one sentence on how the
result contract (`status`, `files`, `message`, `metadata`) let you chain the tools.
