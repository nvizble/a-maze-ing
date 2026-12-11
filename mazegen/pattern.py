"""Encontre espaço para desenhar o 42 sem bloquear entrada, saída e centro."""

Cell = tuple[int, int]

LARGE_42 = (
    "#..#.####",
    "#..#....#",
    "#..#....#",
    "####.####",
    "...#.#...",
    "...#.#...",
    "...#.####",
)

SMALL_42 = (
    "#...###",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.###",
)


def positions_from_center(size: int, pattern_size: int) -> list[int]:
    """Ordene pelo centro e reserve uma célula livre de cada lado."""
    centered_start = size // 2 - pattern_size // 2
    valid_starts = range(1, size - pattern_size)
    return sorted(valid_starts, key=lambda start: abs(start - centered_start))


def pattern_cells(pattern: tuple[str, ...], left: int, top: int) -> set[Cell]:
    """Converta cada # do desenho em uma coordenada da grade."""
    cells = set()
    for y, row in enumerate(pattern):
        for x, pixel in enumerate(row):
            if pixel == "#":
                cells.add((left + x, top + y))
    return cells


def place_42(width: int, height: int, entry: Cell, exit: Cell) -> set[Cell]:
    """Tente primeiro o desenho grande e depois o compacto."""
    center = (width // 2, height // 2)
    protected = {entry, exit, center}
    for pattern in (LARGE_42, SMALL_42):
        pattern_width = len(pattern[0])
        if width < pattern_width + 2 or height < len(pattern) + 2:
            continue
        columns = positions_from_center(width, pattern_width)
        rows = positions_from_center(height, len(pattern))
        for top in rows:
            for left in columns:
                cells = pattern_cells(pattern, left, top)
                if cells.isdisjoint(protected):
                    return cells
    return set()
