"""Chargement des fichiers du pack (YAML sans conversion implicite des dates, JSON, Markdown à en-tête)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


class _Loader(yaml.SafeLoader):
    """SafeLoader adapté au pack.

    - les dates restent des chaînes ISO (les schémas attendent des chaînes) ;
    - seuls ``true``/``false`` sont des booléens : en YAML 1.1, ``NO`` (nord-ouest),
      ``yes``, ``on``, ``off``… seraient sinon convertis silencieusement.
    """


_BOOL = re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$")
_Loader.yaml_implicit_resolvers = {
    k: [(tag, rx) for tag, rx in v if tag not in ("tag:yaml.org,2002:timestamp", "tag:yaml.org,2002:bool")]
    for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
}
for _c in "tTfF":
    _Loader.yaml_implicit_resolvers.setdefault(_c, []).insert(0, ("tag:yaml.org,2002:bool", _BOOL))


def load_yaml(path: Path):
    with open(path, encoding="utf-8") as f:
        return yaml.load(f, Loader=_Loader)  # noqa: S506 — SafeLoader dérivé


def load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_any(path: Path):
    return load_json(path) if path.suffix == ".json" else load_yaml(path)


_FM = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S)


def load_markdown(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = _FM.match(text)
    if not m:
        raise ValueError(f"{path}: en-tête YAML manquant")
    return yaml.load(m.group(1), Loader=_Loader), m.group(2).strip()  # noqa: S506


def rel(f: Path) -> str:
    """Chemin relatif au dépôt si possible, absolu sinon (extension hors dépôt)."""
    try:
        return str(Path(f).resolve().relative_to(ROOT))
    except ValueError:
        return str(Path(f).resolve())


def items(path: Path, key: str) -> list[dict]:
    """Charge une liste d'éléments : fichier unique ou tous les fichiers d'un dossier."""
    files = sorted(path.glob("*.yaml")) + sorted(path.glob("*.json")) if path.is_dir() else [path]
    out = []
    for f in files:
        data = load_any(f)
        if isinstance(data, dict) and key in data:
            for it in data[key]:
                it.setdefault("_fichier", rel(f))
                out.append(it)
    return out


def strip_private(obj):
    if isinstance(obj, dict):
        return {k: strip_private(v) for k, v in obj.items() if not k.startswith("_")}
    if isinstance(obj, list):
        return [strip_private(v) for v in obj]
    return obj
