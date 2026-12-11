"""Confira as propriedades da grade independentemente do gerador."""

import unittest
from collections import deque
from itertools import product

from mazegen import Cell, MazeGenerator

Grid = dict[Cell, int]
Graph = dict[Cell, dict[str, Cell]]

# deslocamento x, deslocamento y, parede local, parede vizinha
DIRECTIONS = {"N": (0, -1, 1, 4), "E": (1, 0, 2, 8),
              "S": (0, 1, 4, 1), "W": (-1, 0, 8, 2)}


class MazeTests(unittest.TestCase):
    """Teste o formato de saída, as passagens e os dois modos."""

    def test_tiny_example(self) -> None:
        """Duas células ligadas têm apenas uma saída cada."""
        maze = MazeGenerator(2, 1, perfect=True).generate()
        self.assertEqual(maze.to_text(), "D7\n\n0,0\n1,0\nE\n")

    def test_seed(self) -> None:
        """A mesma semente deve repetir a grade inteira."""
        maze = MazeGenerator(20, 15, seed=0)
        first = maze.generate().to_text()
        self.assertEqual(first, maze.generate().to_text())
        maze.seed = 1
        self.assertNotEqual(first, maze.generate().to_text())

    def test_invalid_size(self) -> None:
        """Recuse grades sem espaço para o modo escolhido."""
        for width, height in ((0, 4), (2, 2), (9, 1), (1, 1), (10**9, 10**9)):
            with self.assertRaises(ValueError):
                MazeGenerator(width, height)

    def test_logo(self) -> None:
        """Mova o desenho quando o ponto inicial cair sobre um traço."""
        default = MazeGenerator(20, 15)
        self.assertTrue(default.pattern)
        start = min(default.pattern)
        maze = MazeGenerator(20, 15, start).generate()
        self.assertTrue(maze.pattern)
        self.assertNotIn(start, maze.pattern)
        self.assertNotIn((10, 7), maze.pattern)
        self.assertFalse(MazeGenerator(5, 5).pattern)

    def test_solution_api(self) -> None:
        """As duas chamadas públicas devem devolver a mesma solução."""
        maze = MazeGenerator(6, 4, seed=42).generate()
        self.assertEqual(maze.find_shortest_path(), "SESEESEE")
        self.assertEqual(maze.solve(), maze.solution)

    def test_modes(self) -> None:
        """Confira cada combinação de tamanho, modo, algoritmo e semente."""
        sizes = [(2, 3), (3, 3), (9, 7), (20, 15), (31, 21)]
        cases = product(sizes, (False, True), ("DFS", "GROWING"), range(4))
        for size, perfect, algorithm, seed in cases:
            with self.subTest(size=size, perfect=perfect,
                              algorithm=algorithm, seed=seed):
                width, height = size
                maze = MazeGenerator(width, height, perfect=perfect,
                                     algorithm=algorithm, seed=seed)
                maze.generate()
                grid, path = self.read_output(maze)
                graph = self.check_walls(grid)
                self.check_cycles(maze, graph)
                self.check_shortest_path(maze, graph, path)
                self.check_room_sizes(maze, graph)

    def read_output(self, maze: MazeGenerator) -> tuple[Grid, str]:
        """Leia o hexadecimal e confira as dimensões e o desenho."""
        raw, footer = maze.to_text().split("\n\n")
        rows = raw.splitlines()
        self.assertEqual(len(rows), maze.height)
        grid = {}
        for y, row in enumerate(rows):
            self.assertEqual(len(row), maze.width)
            for x, digit in enumerate(row):
                grid[x, y] = int(digit, 16)
        closed = {cell for cell, value in grid.items() if value == 15}
        self.assertEqual(closed, maze.pattern)
        entry, exit, path = footer.splitlines()
        self.assertEqual(entry, "0,0")
        self.assertEqual(exit, f"{maze.width - 1},{maze.height - 1}")
        return grid, path

    def check_walls(self, grid: Grid) -> Graph:
        """Confira as duas faces de cada parede e registre as passagens."""
        graph: Graph = {}
        for (x, y), walls in grid.items():
            if walls == 15:
                continue
            doors = {}
            for letter, (dx, dy, wall, opposite) in DIRECTIONS.items():
                neighbor = (x + dx, y + dy)
                neighbor_walls = grid.get(neighbor, 15)
                self.assertEqual(bool(walls & wall),
                                 bool(neighbor_walls & opposite))
                if not walls & wall:
                    doors[letter] = neighbor
            graph[x, y] = doors
        return graph

    def check_cycles(self, maze: MazeGenerator, graph: Graph) -> None:
        """Conte cada passagem uma vez e confira o modo pedido."""
        edges = sum(len(doors) for doors in graph.values()) // 2
        cycles = edges - len(graph) + 1
        if maze.perfect:
            self.assertEqual(cycles, 0)
        else:
            self.assertGreaterEqual(cycles, 2)
            if maze.width >= 11 and maze.height >= 9:
                for doors in graph.values():
                    self.assertGreaterEqual(len(doors), 2)

    def check_shortest_path(
        self, maze: MazeGenerator, graph: Graph, path: str
    ) -> None:
        """Calcule as distâncias e percorra a rota exportada."""
        distance = {maze.entry: 0}
        queue = deque([maze.entry])
        while queue:
            cell = queue.popleft()
            for neighbor in graph[cell].values():
                if neighbor not in distance:
                    distance[neighbor] = distance[cell] + 1
                    queue.append(neighbor)
        self.assertEqual(set(distance), set(graph))
        self.assertEqual(len(path), distance[maze.exit])
        cell = maze.entry
        for step in path:
            cell = graph[cell][step]
        self.assertEqual(cell, maze.exit)

    def check_room_sizes(self, maze: MazeGenerator, graph: Graph) -> None:
        """Uma sala 3×3 totalmente aberta teria 12 passagens internas."""
        for y in range(maze.height - 2):
            for x in range(maze.width - 2):
                openings = 0
                for offset in range(3):
                    for step in range(2):
                        horizontal = (x + step, y + offset)
                        vertical = (x + offset, y + step)
                        openings += "E" in graph.get(horizontal, {})
                        openings += "S" in graph.get(vertical, {})
                self.assertLess(openings, 12)
