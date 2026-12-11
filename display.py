"""Desenhe cada célula em um terminal com caracteres ASCII."""

import sys
from secrets import randbits
from time import sleep

from configuration import Config
from mazegen import EAST, SOUTH, MazeGenerator, move

COLORS = (36, 34, 35, 37, 33)


def draw_path(canvas: list[list[str]], maze: MazeGenerator) -> None:
    """Marque tanto o centro das células quanto as passagens entre elas."""
    cell = maze.entry
    for direction in maze.solution:
        x, y = cell
        cell = move(cell, direction)
        nx, ny = cell
        canvas[y + ny + 1][x + nx + 1] = "."
        canvas[2 * ny + 1][2 * nx + 1] = "."


def render(maze: MazeGenerator, show_path: bool, color: int = 0) -> str:
    """Monte uma grade de paredes e apague as passagens abertas."""
    canvas = [["#"] * (2 * maze.width + 1)
              for _ in range(2 * maze.height + 1)]
    for y, row in enumerate(maze.grid):
        for x, walls in enumerate(row):
            i, j = 2 * x + 1, 2 * y + 1
            canvas[j][i] = "@" if (x, y) in maze.pattern else " "
            if (x, y) in maze.pattern:
                if (x + 1, y) in maze.pattern:
                    canvas[j][i + 1] = "@"
                if (x, y + 1) in maze.pattern:
                    canvas[j + 1][i] = "@"
            if not walls & EAST:
                canvas[j][i + 1] = " "
            if not walls & SOUTH:
                canvas[j + 1][i] = " "
    if show_path:
        draw_path(canvas, maze)
    for (x, y), marker in ((maze.entry, "S"), (maze.exit, "E")):
        canvas[2 * y + 1][2 * x + 1] = marker
    text = "\n".join("".join(row) for row in canvas)
    if not color:
        return text
    palette = {"@": 93, "S": 92, "E": 91, ".": 97}
    for char, code in palette.items():
        text = text.replace(char, f"\033[{code}m{char}\033[{color}m")
    return f"\033[{color}m{text}\033[0m"


def animate(maze: MazeGenerator, color: int) -> None:
    """Mostre até 60 quadros durante a abertura dos corredores."""
    count = 0
    interval = (maze.width * maze.height + 59) // 60

    def frame() -> None:
        """Redesenhe apenas quando chegar o próximo quadro."""
        nonlocal count
        count += 1
        if count % interval == 0:
            print("\033[H\033[2J" + render(maze, False, color), flush=True)
            sleep(0.025)

    maze.generate(frame)


def run(config: Config) -> None:
    """Salve o primeiro labirinto e abra o menu somente no terminal."""
    maze = config.maze
    if not maze.pattern:
        print("Aviso: espaço insuficiente para o 42 com essas coordenadas.",
              file=sys.stderr)
    if sys.stdin.isatty() and sys.stdout.isatty():
        _loop(config)
    else:
        maze.generate()
        config.output.write_text(maze.to_text(), encoding="ascii")
        print(render(maze, False))


def _loop(config: Config) -> None:
    """Separe ações de visualização das que alteram o arquivo."""
    maze = config.maze
    actions = {"1": "regen", "2": "path", "3": "color", "4": "quit"}
    show_path = False
    palette = 0
    seed = maze.seed
    act = "start"
    while act != "quit":
        if act == "regen":
            if seed is not None:
                seed += 1
        elif act == "path":
            show_path = not show_path
        elif act == "color":
            palette = (palette + 1) % len(COLORS)

        color = COLORS[palette]
        if act in ("start", "regen"):
            maze.seed = seed if seed is not None else randbits(32)
            if config.animation:
                animate(maze, color)
            else:
                maze.generate()
            config.output.write_text(maze.to_text(), encoding="ascii")

        print("\033[H\033[2J" + render(maze, show_path, color))
        print(f"S = Start   E = Exit   SEED={maze.seed}")
        print("[1] New maze   [2] Show/hide path   [3] Colors   [4] Quit")
        key = input("> ").strip().lower()
        act = actions.get(key, "quit" if key == "q" else "")
