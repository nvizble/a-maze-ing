"""Transforme as células do labirinto em um desenho de texto."""

from mazegen import EAST, SOUTH, Cell, MazeGenerator, move

Canvas = list[list[str]]


def canvas_position(cell: Cell) -> tuple[int, int]:
    """Converta (x, y) em linha e coluna, deixando espaço para as paredes."""
    x, y = cell
    return 2 * y + 1, 2 * x + 1


def draw_corridors(maze: MazeGenerator) -> Canvas:
    """Comece com paredes e apague os centros e as passagens abertas."""
    width = 2 * maze.width + 1
    height = 2 * maze.height + 1
    canvas = [["#"] * width for _ in range(height)]

    for y, cells in enumerate(maze.grid):
        for x, walls in enumerate(cells):
            row, column = canvas_position((x, y))
            canvas[row][column] = " "
            # Cada passagem pertence a duas células. Desenhe-a só uma vez.
            if not walls & EAST:
                canvas[row][column + 1] = " "
            if not walls & SOUTH:
                canvas[row + 1][column] = " "
    return canvas


def draw_42(canvas: Canvas, pattern: set[Cell]) -> None:
    """Una as células vizinhas do desenho com traços contínuos."""
    for x, y in pattern:
        row, column = canvas_position((x, y))
        canvas[row][column] = "@"
        if (x + 1, y) in pattern:
            canvas[row][column + 1] = "@"
        if (x, y + 1) in pattern:
            canvas[row + 1][column] = "@"


def draw_path(canvas: Canvas, maze: MazeGenerator) -> None:
    """Marque cada passo e o ponto entre duas células consecutivas."""
    cell = maze.entry
    for direction in maze.solution:
        row, column = canvas_position(cell)
        cell = move(cell, direction)
        next_row, next_column = canvas_position(cell)
        passage_row = (row + next_row) // 2
        passage_column = (column + next_column) // 2
        canvas[passage_row][passage_column] = "."
        canvas[next_row][next_column] = "."


def draw_endpoints(canvas: Canvas, maze: MazeGenerator) -> None:
    """Mantenha a entrada e a saída visíveis por cima da rota."""
    row, column = canvas_position(maze.entry)
    canvas[row][column] = "S"
    row, column = canvas_position(maze.exit)
    canvas[row][column] = "E"


def apply_colors(text: str, wall_color: int) -> str:
    """Aplique as cores ANSI e restaure a cor do terminal no final."""
    colors = {"@": 93, "S": 92, "E": 91, ".": 97}
    walls = f"\033[{wall_color}m"
    for marker, code in colors.items():
        text = text.replace(marker, f"\033[{code}m{marker}{walls}")
    return walls + text + "\033[0m"


def render(maze: MazeGenerator, show_path: bool, color: int = 0) -> str:
    """Monte o desenho em camadas, da grade aos marcadores."""
    canvas = draw_corridors(maze)
    draw_42(canvas, maze.pattern)
    if show_path:
        draw_path(canvas, maze)
    draw_endpoints(canvas, maze)

    text = "\n".join("".join(row) for row in canvas)
    if color:
        return apply_colors(text, color)
    return text
