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


def read_options(path: Path) -> dict[str, str]:
    """Leia uma opção por linha e aponte erros de sintaxe."""
    options: dict[str, str] = {}
    with path.open(encoding="utf-8-sig") as source:
        for number, line in enumerate(source, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            key, separator, value = line.partition("=")
            key, value = key.strip(), value.strip()
            if not separator or not value or "=" in value:
                raise ValueError(f"linha {number}: use CHAVE=VALOR")
            if key not in REQUIRED | OPTIONAL:
                raise ValueError(f"linha {number}: chave desconhecida {key}")
            if key in options:
                raise ValueError(f"linha {number}: {key} repetida")
            options[key] = value
    missing = REQUIRED - options.keys()
    if missing:
        raise ValueError("faltam opções: " + ", ".join(sorted(missing)))
    return options


def boolean(key: str, value: str) -> bool:
    """Aceite somente os dois valores booleanos."""
    if value.lower() not in ("true", "false"):
        raise ValueError(f"{key} deve ser True ou False")
    return value.lower() == "true"


def integer(key: str, value: str) -> int:
    """Identifique o campo quando a conversão falhar."""
    try:
        return int(value)
    except ValueError:
        raise ValueError(f"{key} exige um número inteiro") from None


def point(key: str, value: str) -> Cell:
    """Leia um par x,y."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"{key} deve ter o formato x,y")
    return integer(key, parts[0]), integer(key, parts[1])


def load_config(path: Path) -> Config:
    """Converta as opções e proteja o arquivo de entrada."""
    data = read_options(path)
    output = Path(data["OUTPUT_FILE"])
    if output.exists() and output.samefile(path):
        raise ValueError("OUTPUT_FILE não pode sobrescrever a configuração")
    if output.is_symlink() or (output.exists() and not output.is_file()):
        raise ValueError("OUTPUT_FILE deve indicar um arquivo comum")
    maze = MazeGenerator(
        width=integer("WIDTH", data["WIDTH"]),
        height=integer("HEIGHT", data["HEIGHT"]),
        entry=point("ENTRY", data["ENTRY"]),
        exit=point("EXIT", data["EXIT"]),
        perfect=boolean("PERFECT", data["PERFECT"]),
        seed=integer("SEED", data["SEED"]) if "SEED" in data else None,
        algorithm=data.get("ALGORITHM", "DFS"),
    )
    animation = boolean("ANIMATION", data.get("ANIMATION", "False"))
    return Config(maze, output, animation)
