"""Leia as opções do arquivo de configuração."""

from dataclasses import dataclass
from pathlib import Path

from mazegen import Cell, MazeGenerator

REQUIRED = {"WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"}
OPTIONAL = {"SEED", "ALGORITHM", "ANIMATION"}


@dataclass
class Config:
    """Separe a geração do destino do arquivo e da animação."""

    maze: MazeGenerator
    output: Path
    animation: bool


def parse_option(line: str, number: int) -> tuple[str, str]:
    """Separe uma linha em chave e valor e indique erros de sintaxe."""
    key, separator, value = line.partition("=")
    key = key.strip()
    value = value.strip()
    if not separator or not value or "=" in value:
        raise ValueError(f"linha {number}: use CHAVE=VALOR")
    if key not in REQUIRED | OPTIONAL:
        raise ValueError(f"linha {number}: chave desconhecida {key}")
    return key, value


def read_options(path: Path) -> dict[str, str]:
    """Leia uma opção por linha e aponte erros de sintaxe."""
    options: dict[str, str] = {}
    with path.open(encoding="utf-8-sig") as source:
        for number, line in enumerate(source, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            key, value = parse_option(line, number)
            if key in options:
                raise ValueError(f"linha {number}: {key} repetida")
            options[key] = value
    missing = REQUIRED - options.keys()
    if missing:
        raise ValueError("faltam opções: " + ", ".join(sorted(missing)))
    return options


def parse_boolean(key: str, value: str) -> bool:
    """Aceite somente os dois valores booleanos."""
    if value.lower() not in ("true", "false"):
        raise ValueError(f"{key} deve ser True ou False")
    return value.lower() == "true"


def parse_integer(key: str, value: str) -> int:
    """Identifique o campo quando a conversão falhar."""
    try:
        return int(value)
    except ValueError:
        raise ValueError(f"{key} exige um número inteiro") from None


def parse_coordinates(key: str, value: str) -> Cell:
    """Leia um par x,y."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"{key} deve ter o formato x,y")
    x = parse_integer(key, parts[0])
    y = parse_integer(key, parts[1])
    return x, y


def validate_output(config_path: Path, output: Path) -> None:
    """Proteja a configuração e recuse links e arquivos especiais."""
    if output.exists() and output.samefile(config_path):
        raise ValueError("OUTPUT_FILE não pode sobrescrever a configuração")
    if output.is_symlink() or (output.exists() and not output.is_file()):
        raise ValueError("OUTPUT_FILE deve indicar um arquivo comum")


def load_config(path: Path) -> Config:
    """Monte a configuração a partir das opções do arquivo."""
    data = read_options(path)
    output = Path(data["OUTPUT_FILE"])
    validate_output(path, output)

    seed = None
    if "SEED" in data:
        seed = parse_integer("SEED", data["SEED"])
    maze = MazeGenerator(
        width=parse_integer("WIDTH", data["WIDTH"]),
        height=parse_integer("HEIGHT", data["HEIGHT"]),
        entry=parse_coordinates("ENTRY", data["ENTRY"]),
        exit=parse_coordinates("EXIT", data["EXIT"]),
        perfect=parse_boolean("PERFECT", data["PERFECT"]),
        seed=seed,
        algorithm=data.get("ALGORITHM", "DFS"),
    )
    animation = parse_boolean("ANIMATION", data.get("ANIMATION", "False"))
    return Config(maze, output, animation)
