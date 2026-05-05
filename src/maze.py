from pathlib import Path

Position = tuple[int, int]


class Maze:
    """Load and validate a 2D grid maze from a text file."""

    VALID_SYMBOLS = {"S", "G", "#", "."}
    DIRECTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.name = self.path.stem
        self.grid = self._load_grid()
        self.height = len(self.grid)
        self.width = len(self.grid[0])
        self.walls: set[Position] = set()
        self.start: Position | None = None
        self.goal: Position | None = None
        self._parse_grid()

        if self.start is None or self.goal is None:
            raise ValueError(f"{self.path} must contain exactly one S and one G")

    def _load_grid(self) -> list[list[str]]:
        if not self.path.exists():
            raise FileNotFoundError(f"Maze file not found: {self.path}")

        lines = self.path.read_text(encoding="utf-8").splitlines()
        if not lines:
            raise ValueError(f"{self.path} is empty")

        width = len(lines[0])
        if width == 0:
            raise ValueError(f"{self.path} contains an empty first row")

        for row_index, line in enumerate(lines):
            if len(line) != width:
                raise ValueError(f"{self.path} row {row_index + 1} has inconsistent width")
            invalid = set(line) - self.VALID_SYMBOLS
            if invalid:
                raise ValueError(f"{self.path} contains invalid symbols: {sorted(invalid)}")

        return [list(line) for line in lines]

    def _parse_grid(self) -> None:
        starts = 0
        goals = 0

        for row, line in enumerate(self.grid):
            for col, value in enumerate(line):
                position = (row, col)
                if value == "#":
                    self.walls.add(position)
                elif value == "S":
                    starts += 1
                    self.start = position
                elif value == "G":
                    goals += 1
                    self.goal = position

        if starts != 1 or goals != 1:
            raise ValueError(f"{self.path} must contain exactly one S and one G")

    def neighbors(self, position: Position) -> list[Position]:
        row, col = position
        valid_neighbors: list[Position] = []

        for row_delta, col_delta in self.DIRECTIONS:
            next_position = (row + row_delta, col + col_delta)
            if self.is_open(next_position):
                valid_neighbors.append(next_position)

        return valid_neighbors

    def is_open(self, position: Position) -> bool:
        row, col = position
        return (
            0 <= row < self.height
            and 0 <= col < self.width
            and position not in self.walls
        )
