"""Gere um labirinto com MazeGenerator(20, 15, seed=42).generate().

Leia grid[y][x] para ver as paredes e solution para obter a rota mínima.
"""

from collections import deque
from random import Random
from typing import Callable, Iterator

from .pattern import Cell, place_42

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
ALL_WALLS = NORTH | EAST | SOUTH | WEST
MINIMUM_LOOPS = 2

# A ordem também determina como a semente sorteia os vizinhos.
OFFSETS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
WALL = {"N": NORTH, "E": EAST, "S": SOUTH, "W": WEST}
OPPOSITE_WALL = {"N": SOUTH, "E": WEST, "S": NORTH, "W": EAST}


def move(cell: Cell, direction: str) -> Cell:
    """Retorne as coordenadas depois de um passo."""
    x, y = cell
    dx, dy = OFFSETS[direction]
    return x + dx, y + dy


class MazeGenerator:
    """Construa um labirinto com uma árvore e, se solicitado, crie ciclos."""

    def __init__(self, width: int, height: int, entry: Cell = (0, 0),
                 exit: Cell | None = None, perfect: bool = False,
                 seed: int | None = None, algorithm: str = "DFS") -> None:
        """Valide os parâmetros antes de reservar a grade."""
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit if exit is not None else (width - 1, height - 1)
        self.perfect = perfect
        self.seed = seed
        self.algorithm = algorithm.upper()
        self.grid: list[list[int]] = []
        self.solution = ""
        self._validate()
        self.pattern = place_42(width, height, self.entry, self.exit)

    def _validate(self) -> None:
        """Recuse dimensões, extremos e modos impossíveis."""
        if self.width < 1 or self.height < 1:
            raise ValueError("WIDTH e HEIGHT devem ser positivos")
        if self.width * self.height > 1_000_000:
            raise ValueError("limite de memória de 1 milhão de células")
        if not self.inside(self.entry) or not self.inside(self.exit):
            raise ValueError("ENTRY ou EXIT fora da grade")
        if self.entry == self.exit:
            raise ValueError("ENTRY e EXIT devem ser diferentes")
        if self.algorithm not in ("DFS", "GROWING"):
            raise ValueError("use ALGORITHM=DFS ou GROWING")
        # Uma grade totalmente aberta tem um ciclo por quadrado 2×2.
        max_loops = (self.width - 1) * (self.height - 1)
        if not self.perfect and max_loops < MINIMUM_LOOPS:
            raise ValueError("grade pequena demais para dois ciclos")

    def inside(self, cell: Cell) -> bool:
        """Indique se a célula está na grade."""
        x, y = cell
        return 0 <= x < self.width and 0 <= y < self.height

    def generate(
        self, on_step: Callable[[], None] | None = None
    ) -> "MazeGenerator":
        """Gere um labirinto e guarde o caminho mais curto até a saída."""
        self._initialize_grid()
        self._generate_passages(on_step)

        if not self.perfect:
            loops = self._remove_dead_ends()
            self._ensure_minimum_loops(loops)
            self._prevent_open_3x3_areas()

        self.solution = self.find_shortest_path()
        return self

    def _initialize_grid(self) -> None:
        """Recomece com todas as paredes fechadas e a semente escolhida."""
        self._rng = Random(self.seed)
        self.grid = [[ALL_WALLS] * self.width for _ in range(self.height)]
        self.solution = ""

    def _neighbors(self, cell: Cell) -> Iterator[tuple[str, Cell]]:
        """Liste as células vizinhas sem atravessar a borda nem o 42."""
        for direction in OFFSETS:
            neighbor = move(cell, direction)
            if self.inside(neighbor) and neighbor not in self.pattern:
                yield direction, neighbor

    def _open_passage(self, cell: Cell, direction: str) -> None:
        """Remova a parede dos dois lados da passagem."""
        x, y = cell
        neighbor_x, neighbor_y = move(cell, direction)
        self.grid[y][x] &= ~WALL[direction]
        self.grid[neighbor_y][neighbor_x] &= ~OPPOSITE_WALL[direction]

    def _unvisited_neighbors(
        self, cell: Cell, visited: set[Cell]
    ) -> list[tuple[str, Cell]]:
        """Selecione as vizinhas que ainda podem entrar na árvore."""
        options = []
        for direction, neighbor in self._neighbors(cell):
            if neighbor not in visited:
                options.append((direction, neighbor))
        return options

    def _generate_passages(self, on_step: Callable[[], None] | None) -> None:
        """Ligue cada nova célula à árvore por uma única passagem."""
        active = [self.entry]
        visited = {self.entry}
        while active:
            # DFS continua da última célula. Growing Tree sorteia uma ativa.
            index = -1
            if self.algorithm == "GROWING":
                index = self._rng.randrange(len(active))
            cell = active[index]

            options = self._unvisited_neighbors(cell, visited)
            if not options:
                # Troque com a última para remover sem deslocar a lista.
                active[index] = active[-1]
                active.pop()
                continue

            direction, neighbor = self._rng.choice(options)
            self._open_passage(cell, direction)
            visited.add(neighbor)
            active.append(neighbor)
            if on_step:
                on_step()

    def _removable_walls(self, cell: Cell) -> list[str]:
        """Liste as paredes fechadas que não protegem o 42 nem a borda."""
        x, y = cell
        walls = self.grid[y][x]
        return [direction for direction, _ in self._neighbors(cell)
                if walls & WALL[direction]]

    def _corridor_cells(self) -> Iterator[Cell]:
        """Percorra as células abertas em ordem de leitura."""
        for y, row in enumerate(self.grid):
            for x, walls in enumerate(row):
                if walls != ALL_WALLS:
                    yield x, y

    def _remove_dead_ends(self) -> int:
        """Abra uma segunda saída onde for possível e conte os novos ciclos."""
        loops = 0
        for x, y in self._corridor_cells():
            # Três paredes fechadas deixam apenas uma saída.
            if self.grid[y][x].bit_count() != 3:
                continue
            options = self._removable_walls((x, y))
            if options:
                self._open_passage((x, y), self._rng.choice(options))
                loops += 1
        return loops

    def _ensure_minimum_loops(self, loops: int) -> None:
        """Complete o mínimo de ciclos se dois becos dividiram uma parede."""
        if loops >= MINIMUM_LOOPS:
            return
        for cell in self._corridor_cells():
            for direction in self._removable_walls(cell):
                self._open_passage(cell, direction)
                loops += 1
                if loops == MINIMUM_LOOPS:
                    return
        raise ValueError("não há espaço para dois ciclos")

    def _is_open_3x3(self, left: int, top: int) -> bool:
        """Confira as seis passagens horizontais e as seis verticais."""
        for y in range(top, top + 3):
            for x in range(left, left + 2):
                if self.grid[y][x] & EAST:
                    return False
        for y in range(top, top + 2):
            for x in range(left, left + 3):
                if self.grid[y][x] & SOUTH:
                    return False
        return True

    def _prevent_open_3x3_areas(self) -> None:
        """Feche uma passagem entre o centro e a lateral de cada área 3×3."""
        for top in range(self.height - 2):
            for left in range(self.width - 2):
                if self._is_open_3x3(left, top):
                    # As outras passagens permitem contornar esta parede.
                    self.grid[top + 1][left] |= EAST
                    self.grid[top + 1][left + 1] |= WEST

    def find_shortest_path(self) -> str:
        """Visite as células em ordem de distância usando busca em largura."""
        if not self.grid:
            raise ValueError("chame generate() antes de resolver")

        queue = deque([self.entry])
        visited = {self.entry}
        previous: dict[Cell, tuple[Cell, str]] = {}

        while queue:
            cell = queue.popleft()
            if cell == self.exit:
                return self._reconstruct_path(previous)

            x, y = cell
            for direction, neighbor in self._neighbors(cell):
                if self.grid[y][x] & WALL[direction]:
                    continue
                if neighbor in visited:
                    continue
                visited.add(neighbor)
                previous[neighbor] = cell, direction
                queue.append(neighbor)

        raise ValueError("não existe caminho até EXIT")

    def _reconstruct_path(self, previous: dict[Cell, tuple[Cell, str]]) -> str:
        """Volte da saída até a entrada e inverta a ordem dos passos."""
        steps = []
        cell = self.exit
        while cell != self.entry:
            cell, direction = previous[cell]
            steps.append(direction)
        return "".join(reversed(steps))

    def solve(self) -> str:
        """Preserve a chamada solve() da versão 1.0."""
        return self.find_shortest_path()

    def to_text(self) -> str:
        """Codifique as paredes, os extremos e a solução no formato da 42."""
        if not self.grid:
            raise ValueError("chame generate() antes de exportar")

        lines = []
        for row in self.grid:
            lines.append("".join(f"{walls:X}" for walls in row))
        lines.append("")
        for x, y in (self.entry, self.exit):
            lines.append(f"{x},{y}")
        lines.append(self.solution)
        return "\n".join(lines) + "\n"
