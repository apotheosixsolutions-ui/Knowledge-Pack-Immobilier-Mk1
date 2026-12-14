import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


@pytest.fixture(scope="session")
def pack():
    from kp.pack import load_pack
    return load_pack(ROOT / "packs" / "immobilier")


@pytest.fixture(scope="session")
def fd(pack):
    from kp.rules import FieldDict
    return FieldDict.load(pack)
