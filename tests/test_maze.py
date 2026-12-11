"""Confira as propriedades da grade independentemente do gerador."""

import unittest
from collections import deque

from mazegen import MazeGenerator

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
        for w, h in ((0, 4), (2, 2), (9, 1), (1, 1), (10**9, 10**9)):
            with self.assertRaises(ValueError):
                MazeGenerator(w, h)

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

    def test_modes(self) -> None:
        """Verifique diferentes tamanhos, sementes e algoritmos."""
        for w, h in ((2, 3), (3, 3), (9, 7), (20, 15), (31, 21)):
            for perfect in (False, True):
                for algorithm in ("DFS", "GROWING"):
                    for seed in range(4):
                        with self.subTest(size=(w, h), perfect=perfect,
                                          algorithm=algorithm, seed=seed):
                            maze = MazeGenerator(w, h, perfect=perfect,
                                                 algorithm=algorithm,
                                                 seed=seed)
                            self.check_grid(maze.generate())

    def check_grid(self, maze: MazeGenerator) -> None:
        """Reconstrua o grafo a partir do texto e conte as arestas."""
        raw, footer = maze.to_text().split("\n\n")
        rows = raw.splitlines()
        self.assertEqual(len(rows), maze.height)
        self.assertTrue(all(len(row) == maze.width for row in rows))
        grid = {(x, y): int(char, 16) for y, row in enumerate(rows)
                for x, char in enumerate(row)}
        closed = {cell for cell, value in grid.items() if value == 15}
        self.assertEqual(closed, maze.pattern)
        graph = {}
        for (x, y), walls in grid.items():
            if walls == 15:
                continue
            doors = {}
            for letter, (dx, dy, wall, opposite) in DIRECTIONS.items():
                other = (x + dx, y + dy)
                self.assertEqual(bool(walls & wall),
                                 bool(grid.get(other, 15) & opposite))
                if not walls & wall:
                    doors[letter] = other
            graph[x, y] = doors
            if not maze.perfect and maze.width >= 11 and maze.height >= 9:
                self.assertGreaterEqual(len(doors), 2)

        distance = {maze.entry: 0}
        queue = deque([maze.entry])
        while queue:
            cell = queue.popleft()
            for other in graph[cell].values():
                if other not in distance:
                    distance[other] = distance[cell] + 1
                    queue.append(other)
        self.assertEqual(set(distance), set(graph))
        edges = sum(map(len, graph.values())) // 2
        cycles = edges - len(graph) + 1
        if maze.perfect:
            self.assertEqual(cycles, 0)
        else:
            self.assertGreaterEqual(cycles, 2)

        path = footer.splitlines()[2]
        self.assertEqual(len(path), distance[maze.exit])
        cell = maze.entry
        for step in path:
            cell = graph[cell][step]
        self.assertEqual(cell, maze.exit)

        for y in range(maze.height - 2):
            for x in range(maze.width - 2):
                openings = 0
                for i in range(3):
                    for j in range(2):
                        openings += "E" in graph.get((x + j, y + i), {})
                        openings += "S" in graph.get((x + i, y + j), {})
                self.assertLess(openings, 12)
