# A* vs Greedy Best-First Search Maze Project

This project compares A* Search and Greedy Best-First Search for maze navigation
on two-dimensional grid mazes. Both algorithms use the Manhattan distance
heuristic, but they use it in different ways. A* considers both the cost already
spent and the estimated distance remaining, while Greedy Best-First Search only
uses the estimated remaining distance.

## Algorithms

- A* Search with Manhattan distance
- Greedy Best-First Search with Manhattan distance

Each move has a unit cost. The agent can move up, right, down, or left, but it
cannot move diagonally or pass through walls.

## Maze Format

Maze files are stored in `mazes/` as plain text grids.

Symbols:

- `S` = start position
- `G` = goal position
- `#` = wall
- `.` = open cell

The project includes four maze instances: `easy`, `medium`, `hard`, and `trap`.

## Installation

Install the required Python dependencies from the project root:

```bash
python -m pip install -r requirements.txt
```

Using a virtual environment is optional, but recommended:

```bash
python -m venv .venv

# macOS/Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate

python -m pip install -r requirements.txt
```

## Running the Experiment

From the project root, run:

```bash
python main.py
```

This runs both algorithms on all four mazes and prints a summary table in the
terminal.

## Outputs

Running the project creates these files and folders:

- `results/results.csv` with the experiment metrics
- `results/paths.txt` with the path coordinates returned by each algorithm
- `results/figures/` with solved maze images and comparison charts

Generated figure files under `results/figures/` are ignored by Git. The
directory is kept in the repository with `.gitkeep`, and `report/figures` is a
symbolic link to `../results/figures` so the LaTeX report can use the same
generated images without duplicating them.

The reported runtime values may be slightly different on another machine,
because the mazes are small and the measured times are under one millisecond.

## Building the Report PDF

The LaTeX report is in `report/report.tex`. From the project root, the PDF can
be generated with Docker:

```bash
docker run --rm \
  --volume "$(pwd)":/data \
  --user "$(id -u):$(id -g)" \
  --workdir /data/report \
  texlive/texlive \
  latexmk -xelatex -outdir=./log -out2dir=./build -jobname=report report.tex
```

The generated PDF will be written to `report/build/report.pdf`.

Before building the report, run `python main.py` if the figure files do not
already exist in `results/figures/`.
