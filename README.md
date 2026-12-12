*This project has been created as part of the 42 curriculum by joaopedr, araissa-.*

# A-Maze-ing

## Description

Generate a maze, explore it in the terminal and save its shortest path.
The default board has loops. Set `PERFECT=True` for a single route between any two corridors.
Read the [guia em português](EXPLICACAO.md) for a worked example you can explain on paper.

## Instructions

Use Python 3.10 or newer. The program needs only the standard library.

```sh
python3 a_maze_ing.py config.txt
```

Type a number and press Enter. Use **1** to regenerate and save, **2** to toggle the shortest path,
**3** to change wall colors and **4** to quit. The terminal prints the current seed.
With redirected input or output, the program prints the board once and exits.

`S` marks the entrance, `E` the exit, `#` a wall, `@` the 42 and `.` the shortest route.
For the default maze, use a terminal at least 60 columns wide and 35 rows high.

### Development tools

```sh
make install       # create .venv and install development tools
make run           # or make run CONFIG=another.txt
make debug         # start pdb
make test          # run the local unit tests
make lint          # flake8 and mypy
make lint-strict   # flake8 and strict mypy
make package       # rebuild the wheel in this directory
make clean         # remove caches and build intermediates
```

### Complete structure and format of your config file

Write one `KEY=VALUE` per line in UTF-8. Blank lines and lines starting with `#` are ignored.
Keys are uppercase and unique. The first six keys below are mandatory.

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=False
# Optional
SEED=42
ALGORITHM=DFS
ANIMATION=False
```

- `WIDTH` and `HEIGHT` are positive integers. A memory guard limits the grid to one million cells.
- `ENTRY` and `EXIT` are distinct cells inside the grid. Coordinates start at the top left.
  Increase x to move right and y to move down.
- `OUTPUT_FILE` points to a writable file relative to the working directory or an absolute path.
  Each generation replaces its contents. Use a dedicated output file.
- `PERFECT` accepts True or False. A playable board needs room for at least two independent cycles.
  A single row, a single column or a 2×2 board can only be perfect.
- `SEED` is an optional integer. Omit it for a random seed. With a fixed seed, each regeneration adds one.
- `ALGORITHM` accepts DFS or GROWING. DFS is the default.
- `ANIMATION=True` shows the initial carving in the terminal. It defaults to False.

The generator tries a 9×7 logo, then a 7×5 version. A one-cell margin keeps the outer route open.
It shifts the logo to protect the entrance, exit and center. If neither fits, it prints a warning.

### Output

Each row contains one hexadecimal digit per cell. Add the values of the closed walls.
North is 1, east 2, south 4 and west 8. For example, `A` means east and west are closed.
A blank line separates the rows from the entry, exit and shortest path on three lines.
Every line ends with a newline.

## Design

### Maze generation algorithm you chose

DFS uses a stack of active cells. Each new passage connects one visited cell to one unvisited cell.
When a cell has no new neighbor, the algorithm goes back.
The Growing Tree variant picks a random active cell instead of the most recent one.

### Why you chose this algorithm

Each step adds one cell and one edge. This makes the tree easy to verify.
An explicit stack also works for long corridors without recursive calls.
DFS tends to make winding paths. Random selection produces more branches.

In playable mode, we open a second passage at each dead end wherever possible.
We ensure at least two independent cycles and put a wall inside any fully open 3×3 room.
A detour around that wall preserves connectivity. A tight bend inside the compact 42 can enclose a tip.
The subject analyzer counts these separately.

Breadth-first search visits cells in order of distance. It stores the first predecessor of each cell.
Following those links backward and reversing the directions gives a shortest path.

### What part of your code is reusable, and how

Install the wheel in a virtual environment with `python3 -m pip install mazegen-1.1.0-py3-none-any.whl`.
The package has no terminal or file dependencies.

```python
from mazegen import MazeGenerator

maze = MazeGenerator(20, 15, entry=(0, 0), exit=(19, 14),
                     seed=42, perfect=False, algorithm="DFS")
maze.generate()
print(maze.grid[0][0])  # grid[y][x] is a wall mask from 0 to 15
print(maze.solution)    # shortest route in N, E, S, W
print(maze.to_text())   # complete file contents
```

The default exit is the bottom-right cell.
Call `maze.find_shortest_path()` to recompute the route. The original `maze.solve()` method still works.
Use `maze.pattern` to find the closed logo cells.
The MIT license allows reuse and redistribution with the license notice.

## Team and project management

### Roles of each team member

The project team includes joaopedr and araissa-.
joaopedr supplied the assignment and set the learning and testing goals.
Codex generated the implementation, tests and documentation. No peer review is claimed.

### Anticipated planning

The plan was to generate a tree, solve it and add the interface.
Version 2.3 added a separate verification step for playable boards and licensing.

### What worked well and what could be improved

Separating the generator from the terminal made it possible to test the wheel independently.
A scrolling viewport would help with mazes larger than the terminal.

## Resources

- [42 subject v2.3](https://cdn.intra.42.fr/pdf/pdf/229654/en.subject.pdf)
- [Growing Tree](https://weblog.jamisbuck.org/2011/1/27/maze-generation-growing-tree-algorithm)
- [Breadth-first search](https://cp-algorithms.com/graph/breadth-first-search.html)
- [Python deque](https://docs.python.org/3/library/collections.html#collections.deque)
- AI use included interpreting the specification, writing the generator and CLI,
  preparing the package, running third-party checkers and creating the study guide.
