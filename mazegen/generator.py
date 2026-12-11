"""Gere um labirinto com MazeGenerator(20, 15, seed=42).generate().

Leia grid[y][x] para ver as paredes e solution para obter a rota mínima.
"""

from collections import deque
from random import Random
from typing import Callable, Iterator

Cell = tuple[int, int]
NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
# Para cada passo, guardamos o deslocamento e as duas faces da parede.
STEPS = {
    "N": (0, -1, NORTH, SOUTH),
    "E": (1, 0, EAST, WEST),
    "S": (0, 1, SOUTH, NORTH),
    "W": (-1, 0, WEST, EAST),
}


def move(cell: Cell, direction: str) -> Cell:
    """Retorne as coordenadas depois de um passo."""
    x, y = cell
    dx, dy, _, _ = STEPS[direction]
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
        self.pattern = self._place_pattern()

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
        if not self.perfect and (self.width - 1) * (self.height - 1) < 2:
            raise ValueError("grade pequena demais para dois ciclos")

    def inside(self, cell: Cell) -> bool:
        """Indique se a célula está na grade."""
        x, y = cell
        return 0 <= x < self.width and 0 <= y < self.height

    def _place_pattern(self) -> set[Cell]:
        """Centralize o 42 com uma margem livre e preserve os extremos."""
        centre = (self.width // 2, self.height // 2)
        protected = {self.entry, self.exit, centre}
        large = ["#..#.####",
                 "#..#....#",
                 "#..#....#",
                 "####.####",
                 "...#.#...",
                 "...#.#...",
                 "...#.####"]
        small = ["#...###",
                 "#.....#",
                 "###.###",
                 "..#.#..",
                 "..#.###"]
        for pixels in (large, small):
            width = len(pixels[0])
            left = centre[0] - width // 2
            top = centre[1] - len(pixels) // 2
            if self.width < width + 2 or self.height < len(pixels) + 2:
                continue
            columns = sorted(range(1, self.width - width),
                             key=lambda x: abs(x - left))
            rows = sorted(range(1, self.height - len(pixels)),
                          key=lambda y: abs(y - top))
            for y in rows:
                for x in columns:
                    cells = {(x + i, y + j)
                             for j, row in enumerate(pixels)
                             for i, char in enumerate(row) if char == "#"}
                    if cells.isdisjoint(protected):
                        return cells
        return set()

    def _neighbors(self, cell: Cell) -> Iterator[tuple[str, Cell]]:
        """Liste os vizinhos dentro da grade e fora do desenho."""
        for direction in STEPS:
            other = move(cell, direction)
            if self.inside(other) and other not in self.pattern:
                yield direction, other

    def _open(self, cell: Cell, direction: str) -> None:
        """Apague a mesma parede nas duas células que a compartilham."""
        x, y = cell
        dx, dy, wall, opposite = STEPS[direction]
        self.grid[y][x] &= ~wall
        self.grid[y + dy][x + dx] &= ~opposite

    def generate(
        self, on_step: Callable[[], None] | None = None
    ) -> "MazeGenerator":
        """Gere a grade, calcule a solução e devolva o próprio objeto."""
        self._rng = Random(self.seed)
        self.grid = [[15] * self.width for _ in range(self.height)]
        self.solution = ""
        self._carve(on_step)
        if not self.perfect:
            self._braid()
            self._split_rooms()
        self.solution = self.solve()
        return self

    def _carve(self, on_step: Callable[[], None] | None) -> None:
        """Ligue cada nova célula à árvore por uma única passagem."""
        active = [self.entry]
        visited = {self.entry}
        while active:
            index = -1
            if self.algorithm == "GROWING":
                index = self._rng.randrange(len(active))
            cell = active[index]
            options = [(d, n) for d, n in self._neighbors(cell)
                       if n not in visited]
            if not options:
                # Trocar com a última evita deslocar a lista inteira.
                active[index] = active[-1]
                active.pop()
                continue
            direction, other = self._rng.choice(options)
            self._open(cell, direction)
            visited.add(other)
            active.append(other)
            if on_step:
                on_step()

    def _closed_doors(self, cell: Cell) -> list[str]:
        """Encontre paredes que podemos abrir sem tocar no 42 ou na borda."""
        x, y = cell
        return [d for d, _ in self._neighbors(cell)
                if self.grid[y][x] & STEPS[d][2]]

    def _braid(self) -> None:
        """Dê outra saída a cada beco e garanta pelo menos dois ciclos."""
        loops = 0
        for y, row in enumerate(self.grid):
            for x, walls in enumerate(row):
                if walls.bit_count() == 3:
                    doors = self._closed_doors((x, y))
                    if doors:
                        self._open((x, y), self._rng.choice(doors))
                        loops += 1

        # Em grades pequenas, dois becos podem compartilhar uma porta.
        if loops < 2:
            self._add_loops(2 - loops)

    def _add_loops(self, count: int) -> None:
        """Abra as passagens que ainda faltam para o mínimo de ciclos."""
        for y, row in enumerate(self.grid):
            for x, walls in enumerate(row):
                if walls == 15:
                    continue
                for direction in self._closed_doors((x, y)):
                    self._open((x, y), direction)
                    count -= 1
                    if count == 0:
                        return
        raise ValueError("não há espaço para dois ciclos")

    def _split_rooms(self) -> None:
        """Corte cada área aberta 3x3 sem isolar nenhuma célula."""
        for y in range(self.height - 2):
            for x in range(self.width - 2):
                horizontal = all(not self.grid[j][i] & EAST
                                 for j in range(y, y + 3)
                                 for i in range(x, x + 2))
                if horizontal and all(not self.grid[j][i] & SOUTH
                                      for j in range(y, y + 2)
                                      for i in range(x, x + 3)):
                    # Sobram três saídas no centro e duas na lateral.
                    self.grid[y + 1][x] |= EAST
                    self.grid[y + 1][x + 1] |= WEST

    def solve(self) -> str:
        """Use busca em largura para encontrar um caminho mínimo."""
        if not self.grid:
            raise ValueError("chame generate() antes de resolver")
        queue = deque([self.entry])
        previous: dict[Cell, tuple[Cell, str]] = {}
        seen = {self.entry}
        while queue:
            current = queue.popleft()
            if current == self.exit:
                break
            x, y = current
            for direction, other in self._neighbors(current):
                wall = STEPS[direction][2]
                if other not in seen and not self.grid[y][x] & wall:
                    seen.add(other)
                    previous[other] = current, direction
                    queue.append(other)

        if self.exit not in seen:
            raise ValueError("não existe caminho até EXIT")
        route = []
        current = self.exit
        while current != self.entry:
            current, direction = previous[current]
            route.append(direction)
        return "".join(reversed(route))

    def to_text(self) -> str:
        """Codifique as paredes, os extremos e a solução no formato da 42."""
        if not self.grid:
            raise ValueError("chame generate() antes de exportar")
        lines = ["".join(f"{walls:X}" for walls in row) for row in self.grid]
        lines.append("")
        for x, y in (self.entry, self.exit):
            lines.append(f"{x},{y}")
        lines.append(self.solution)
        return "\n".join(lines) + "\n"
