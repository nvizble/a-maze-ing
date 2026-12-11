"""Teste o programa com arquivos temporários e entradas simuladas."""

import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from configuration import Config, load_config
from display import run
from mazegen import MazeGenerator

ROOT = Path(__file__).resolve().parents[1]


class ProgramTests(unittest.TestCase):
    """Confira a leitura da configuração e os comandos do terminal."""

    def setUp(self) -> None:
        """Crie um diretório isolado para cada caso."""
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "config.txt"
        self.output = self.path.with_name("maze.txt")
        self.data = ("WIDTH=20\nHEIGHT=15\nENTRY=0,0\nEXIT=19,14\n"
                     f"OUTPUT_FILE={self.output}\nPERFECT=False\nSEED=42\n")
        self.path.write_text(self.data, encoding="utf-8")

    def test_noninteractive(self) -> None:
        """Confirme que o comando funciona com entrada fechada."""
        result = subprocess.run(
            [sys.executable, str(ROOT / "a_maze_ing.py"), str(self.path)],
            stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = load_config(self.path).maze.generate().to_text()
        self.assertEqual(self.output.read_bytes(), expected.encode("ascii"))

    def test_bad_input(self) -> None:
        """Não aceite chaves extras, valores inválidos ou opções ausentes."""
        for bad in ("", "# teste", self.data + "WIDTH=8",
                    self.data + "UNKNOWN=1", self.data + "linha solta",
                    self.data.replace("HEIGHT=15", "HEIGHT=1.5"),
                    self.data.replace("ENTRY=0,0", "ENTRY=5"),
                    self.data.replace("ENTRY=0,0", "ENTRY=-1,0"),
                    self.data.replace("PERFECT=False", "PERFECT=1"),
                    self.data.replace(str(self.output), str(self.path))):
            self.path.write_text(bad, encoding="utf-8")
            with self.assertRaises(ValueError):
                load_config(self.path)
        self.assertFalse(self.output.exists())

    def simulate_menu(self, config: Config, keys: list[str]) -> list[str]:
        """Simule um terminal e devolva cada tela exibida pelo menu."""
        screen = StringIO()
        with (
            patch("sys.stdin.isatty", return_value=True),
            redirect_stdout(screen),
            patch.object(screen, "isatty", return_value=True),
            patch("display.sleep"),
            patch("builtins.input", side_effect=keys),
        ):
            run(config)
        return screen.getvalue().split("S = Start")

    def test_random_seed(self) -> None:
        """Sem semente fixa, sorteie uma a cada geração."""
        config = load_config(self.path)
        config.maze.seed = None
        with patch("display.randbits", side_effect=[37, 99]):
            frames = self.simulate_menu(config, ["3", "1", "4"])
        self.assertIn("SEED=37", frames[1])
        self.assertIn("SEED=37", frames[2])
        self.assertIn("SEED=99", frames[3])

    def test_menu(self) -> None:
        """Teste a animação, a rota, as cores e a regeneração."""
        config = load_config(self.path)
        config.animation = True
        frames = self.simulate_menu(config, ["2", "3", "2", "1", "4"])
        self.assertEqual(len(frames), 6)
        self.assertNotIn(".", frames[0])
        self.assertIn(".", frames[1])
        self.assertIn("\033[34m", frames[2])
        self.assertNotIn(".", frames[3])
        expected = MazeGenerator(20, 15, seed=43).generate().to_text()
        self.assertEqual(self.output.read_text(), expected)
