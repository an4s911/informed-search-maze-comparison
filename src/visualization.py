from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from src.experiments import ExperimentRecord
from src.maze import Position
from src.utils import ensure_directory, safe_filename


def save_solution_images(records: list[ExperimentRecord], figures_dir: Path) -> None:
    ensure_directory(figures_dir)

    for record in records:
        filename = f"{record.maze_name}_{safe_filename(record.algorithm_name)}.png"
        _save_solution_image(record, figures_dir / filename)


def save_comparison_charts(records: list[ExperimentRecord], figures_dir: Path) -> None:
    ensure_directory(figures_dir)
    _save_bar_chart(
        records,
        metric_name="path_length",
        ylabel="Path Length (moves)",
        output_path=figures_dir / "path_length_comparison.png",
    )
    _save_bar_chart(
        records,
        metric_name="nodes_expanded",
        ylabel="Nodes Expanded",
        output_path=figures_dir / "nodes_expanded_comparison.png",
    )
    _save_bar_chart(
        records,
        metric_name="runtime_ms",
        ylabel="Runtime (ms)",
        output_path=figures_dir / "runtime_comparison.png",
    )


def _save_solution_image(record: ExperimentRecord, output_path: Path) -> None:
    maze = record.maze
    path_positions = set(record.result.path)
    data: list[list[int]] = []

    for row in range(maze.height):
        data_row: list[int] = []
        for col in range(maze.width):
            position = (row, col)
            data_row.append(_cell_value(position, maze.start, maze.goal, maze.walls, path_positions))
        data.append(data_row)

    cmap = ListedColormap(["white", "black", "#4C78A8", "#54A24B", "#F58518"])

    fig_width = max(5, maze.width * 0.45)
    fig_height = max(4, maze.height * 0.45)
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.imshow(data, cmap=cmap, vmin=0, vmax=4)
    ax.set_title(f"{record.maze_name} - {record.algorithm_name}")
    ax.set_xticks(range(maze.width))
    ax.set_yticks(range(maze.height))
    ax.set_xticklabels([])
    ax.set_yticklabels([])
    ax.grid(color="#d0d0d0", linewidth=0.5)
    ax.tick_params(length=0)

    legend_items = [
        Patch(facecolor="white", edgecolor="#999999", label="Empty"),
        Patch(facecolor="black", label="Wall"),
        Patch(facecolor="#4C78A8", label="Path"),
        Patch(facecolor="#54A24B", label="Start"),
        Patch(facecolor="#F58518", label="Goal"),
    ]
    ax.legend(handles=legend_items, loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=5)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def _cell_value(
    position: Position,
    start: Position | None,
    goal: Position | None,
    walls: set[Position],
    path_positions: set[Position],
) -> int:
    if position == start:
        return 3
    if position == goal:
        return 4
    if position in walls:
        return 1
    if position in path_positions:
        return 2
    return 0


def _save_bar_chart(
    records: list[ExperimentRecord],
    metric_name: str,
    ylabel: str,
    output_path: Path,
) -> None:
    maze_names = list(dict.fromkeys(record.maze_name for record in records))
    algorithm_names = list(dict.fromkeys(record.algorithm_name for record in records))
    values_by_algorithm: dict[str, list[float]] = {name: [] for name in algorithm_names}

    for algorithm_name in algorithm_names:
        for maze_name in maze_names:
            record = next(
                item
                for item in records
                if item.algorithm_name == algorithm_name and item.maze_name == maze_name
            )
            values_by_algorithm[algorithm_name].append(_metric_value(record, metric_name))

    x_positions = list(range(len(maze_names)))
    bar_width = 0.35

    fig, ax = plt.subplots(figsize=(8, 4.5))
    for index, algorithm_name in enumerate(algorithm_names):
        offsets = [
            position + (index - (len(algorithm_names) - 1) / 2) * bar_width
            for position in x_positions
        ]
        ax.bar(offsets, values_by_algorithm[algorithm_name], width=bar_width, label=algorithm_name)

    ax.set_title(ylabel)
    ax.set_xlabel("Maze")
    ax.set_ylabel(ylabel)
    ax.set_xticks(x_positions)
    ax.set_xticklabels(maze_names)
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def _metric_value(record: ExperimentRecord, metric_name: str) -> float:
    if metric_name == "path_length":
        return float(record.result.path_length or 0)
    if metric_name == "nodes_expanded":
        return float(record.result.nodes_expanded)
    if metric_name == "runtime_ms":
        return record.result.runtime_ms
    raise ValueError(f"Unknown metric: {metric_name}")
