import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from src.algorithms import SearchResult, a_star_search, greedy_best_first_search
from src.maze import Maze
from src.utils import ensure_directory

SearchFunction = Callable[[Maze], SearchResult]


@dataclass(frozen=True)
class ExperimentRecord:
    maze_name: str
    algorithm_name: str
    maze: Maze
    result: SearchResult


ALGORITHMS: tuple[tuple[str, SearchFunction], ...] = (
    ("A*", a_star_search),
    ("Greedy Best-First", greedy_best_first_search),
)

MAZE_FILES = ("easy.txt", "medium.txt", "hard.txt", "trap.txt")


def run_experiments(mazes_dir: Path, results_dir: Path) -> list[ExperimentRecord]:
    ensure_directory(results_dir)

    records: list[ExperimentRecord] = []
    for maze_file in MAZE_FILES:
        maze = Maze(mazes_dir / maze_file)
        for algorithm_name, search_function in ALGORITHMS:
            result = search_function(maze)
            records.append(
                ExperimentRecord(
                    maze_name=maze.name,
                    algorithm_name=algorithm_name,
                    maze=maze,
                    result=result,
                )
            )

    _write_results_csv(records, results_dir / "results.csv")
    _write_paths(records, results_dir / "paths.txt")
    _print_summary(records)
    return records


def _write_results_csv(records: list[ExperimentRecord], path: Path) -> None:
    fieldnames = [
        "maze",
        "algorithm",
        "path_found",
        "path_length",
        "nodes_expanded",
        "runtime_ms",
    ]

    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            result = record.result
            writer.writerow(
                {
                    "maze": record.maze_name,
                    "algorithm": record.algorithm_name,
                    "path_found": bool(result.path),
                    "path_length": "" if result.path_length is None else result.path_length,
                    "nodes_expanded": result.nodes_expanded,
                    "runtime_ms": f"{result.runtime_ms:.3f}",
                }
            )


def _write_paths(records: list[ExperimentRecord], path: Path) -> None:
    with path.open("w", encoding="utf-8") as paths_file:
        for record in records:
            result = record.result
            path_length = "N/A" if result.path_length is None else str(result.path_length)
            paths_file.write(f"Maze: {record.maze_name}\n")
            paths_file.write(f"Algorithm: {record.algorithm_name}\n")
            paths_file.write(f"Path found: {bool(result.path)}\n")
            paths_file.write(f"Path length: {path_length}\n")
            paths_file.write(f"Path coordinates: {result.path}\n")
            paths_file.write("\n")


def _print_summary(records: list[ExperimentRecord]) -> None:
    rows = [
        (
            record.maze_name,
            record.algorithm_name,
            "yes" if record.result.path else "no",
            "N/A" if record.result.path_length is None else str(record.result.path_length),
            str(record.result.nodes_expanded),
            f"{record.result.runtime_ms:.3f}",
        )
        for record in records
    ]

    headers = ("Maze", "Algorithm", "Found", "Path Length", "Expanded", "Runtime ms")
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]

    print(_format_row(headers, widths))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(_format_row(row, widths))


def _format_row(row: tuple[str, ...], widths: list[int]) -> str:
    return " | ".join(value.ljust(width) for value, width in zip(row, widths))
