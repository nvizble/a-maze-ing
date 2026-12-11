"""Controle a interação com o terminal."""

import sys
from math import ceil
from secrets import randbits
from time import sleep

from configuration import Config
from mazegen import MazeGenerator
from rendering import render

WALL_COLORS = (36, 34, 35, 37, 33)
CLEAR_SCREEN = "\033[H\033[2J"
MAX_FRAMES = 60


def run(config: Config) -> None:
    """Abra o menu em um terminal ou imprima uma única grade."""
    if not config.maze.pattern:
        print("Aviso: espaço insuficiente para o 42 com essas coordenadas.",
              file=sys.stderr)

    if sys.stdin.isatty() and sys.stdout.isatty():
        _loop(config)
    else:
        generate_and_save(config)
        print(render(config.maze, show_path=False))


def _loop(config: Config) -> None:
    """Trate um comando de cada vez e preserve o estado da visualização."""
    show_path = False
    color_index = 0
    seed = config.maze.seed
    if seed is None:
        config.maze.seed = randbits(32)
    generate_and_save(config, WALL_COLORS[color_index])

    while True:
        show_menu(config.maze, show_path, WALL_COLORS[color_index])
        act = read_action()
        if act == "quit":
            return
        if act == "regen":
            if seed is not None:
                seed += 1
            config.maze.seed = seed if seed is not None else randbits(32)
            generate_and_save(config, WALL_COLORS[color_index])
        elif act == "path":
            show_path = not show_path
        elif act == "color":
            color_index = (color_index + 1) % len(WALL_COLORS)


def show_menu(maze: MazeGenerator, show_path: bool, color: int) -> None:
    """Mostre o labirinto atual, a semente e os comandos disponíveis."""
    print(CLEAR_SCREEN + render(maze, show_path, color))
    print(f"S = Start   E = Exit   SEED={maze.seed}")
    print("[1] New maze   [2] Show/hide path   [3] Colors   [4] Quit")


def read_action() -> str:
    """Traduza a tecla digitada em uma ação do menu."""
    actions = {"1": "regen", "2": "path", "3": "color",
               "4": "quit", "q": "quit"}
    key = input("> ").strip().lower()
    return actions.get(key, "")


def generate_and_save(config: Config, color: int | None = None) -> None:
    """Salve uma nova grade e anime a geração apenas no modo interativo."""
    maze = config.maze
    if color is not None and config.animation:
        animate(maze, color)
    else:
        maze.generate()
    config.output.write_text(maze.to_text(), encoding="ascii")


def animate(maze: MazeGenerator, color: int) -> None:
    """Limite o número de quadros durante a abertura das passagens."""
    steps = 0
    interval = ceil(maze.width * maze.height / MAX_FRAMES)

    def draw_frame() -> None:
        """Redesenhe o labirinto a cada intervalo de passos."""
        nonlocal steps
        steps += 1
        if steps % interval == 0:
            print(CLEAR_SCREEN + render(maze, False, color), flush=True)
            sleep(0.025)

    maze.generate(on_step=draw_frame)
