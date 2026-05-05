from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from time import perf_counter

from src.maze import Maze, Position


@dataclass(frozen=True)
class SearchResult:
    path: list[Position]
    path_length: int | None
    nodes_expanded: int
    runtime_ms: float


def manhattan_distance(position: Position, goal: Position) -> int:
    return abs(position[0] - goal[0]) + abs(position[1] - goal[1])


def a_star_search(maze: Maze) -> SearchResult:
    start_time = perf_counter()
    start = _required_position(maze.start, "start")
    goal = _required_position(maze.goal, "goal")

    frontier: list[tuple[int, int, int, Position]] = []
    tie_breaker = count()
    heappush(frontier, (manhattan_distance(start, goal), next(tie_breaker), 0, start))

    came_from: dict[Position, Position | None] = {start: None}
    cost_so_far: dict[Position, int] = {start: 0}
    nodes_expanded = 0

    while frontier:
        _, _, current_cost, current = heappop(frontier)
        if current_cost != cost_so_far[current]:
            continue

        nodes_expanded += 1

        if current == goal:
            return _finish(came_from, goal, nodes_expanded, start_time)

        for neighbor in maze.neighbors(current):
            new_cost = cost_so_far[current] + 1
            if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                cost_so_far[neighbor] = new_cost
                priority = new_cost + manhattan_distance(neighbor, goal)
                heappush(frontier, (priority, next(tie_breaker), new_cost, neighbor))
                came_from[neighbor] = current

    return _no_path(nodes_expanded, start_time)


def greedy_best_first_search(maze: Maze) -> SearchResult:
    start_time = perf_counter()
    start = _required_position(maze.start, "start")
    goal = _required_position(maze.goal, "goal")

    frontier: list[tuple[int, int, Position]] = []
    tie_breaker = count()
    heappush(frontier, (manhattan_distance(start, goal), next(tie_breaker), start))

    came_from: dict[Position, Position | None] = {start: None}
    visited: set[Position] = {start}
    nodes_expanded = 0

    while frontier:
        _, _, current = heappop(frontier)
        nodes_expanded += 1

        if current == goal:
            return _finish(came_from, goal, nodes_expanded, start_time)

        for neighbor in maze.neighbors(current):
            if neighbor not in visited:
                visited.add(neighbor)
                came_from[neighbor] = current
                priority = manhattan_distance(neighbor, goal)
                heappush(frontier, (priority, next(tie_breaker), neighbor))

    return _no_path(nodes_expanded, start_time)


def _required_position(position: Position | None, label: str) -> Position:
    if position is None:
        raise ValueError(f"Maze {label} position is missing")
    return position


def _finish(
    came_from: dict[Position, Position | None],
    goal: Position,
    nodes_expanded: int,
    start_time: float,
) -> SearchResult:
    path = _reconstruct_path(came_from, goal)
    return SearchResult(
        path=path,
        path_length=len(path) - 1,
        nodes_expanded=nodes_expanded,
        runtime_ms=(perf_counter() - start_time) * 1000,
    )


def _no_path(nodes_expanded: int, start_time: float) -> SearchResult:
    return SearchResult(
        path=[],
        path_length=None,
        nodes_expanded=nodes_expanded,
        runtime_ms=(perf_counter() - start_time) * 1000,
    )


def _reconstruct_path(
    came_from: dict[Position, Position | None],
    goal: Position,
) -> list[Position]:
    current: Position | None = goal
    path: list[Position] = []

    while current is not None:
        path.append(current)
        current = came_from[current]

    path.reverse()
    return path
