import copy
import json
from pathlib import Path

import pytest

from kp.rules import expand, self_test_rule, static_check_rule, validate_releve
from kp.expr import ExprError, evaluate

ROOT = Path(__file__).resolve().parents[1]


def test_toutes_les_regles_passent_leurs_jeux_d_essai(pack, fd):
    errs = []
    for r in pack.rules.values():
        errs += static_check_rule(r) or self_test_rule(r, pack, fd)
    assert errs == []


@pytest.mark.parametrize("expr", [
    "__import__('os')", "o.__class__", "(lambda: 1)()", "open('x')", "v('a')[0]", "2 ** 999999",
])
def test_langage_d_expression_restreint(expr):
    with pytest.raises(ExprError):
        evaluate(expr, {"v": lambda f: None, "o": {}})


def test_exemple_synthetique(pack, fd):
    rel = json.loads((ROOT / "packs/immobilier/examples/releve_exemple_synthetique.json").read_text(encoding="utf-8"))
    ids = {s["regle"] for s in validate_releve(rel, pack, fd)}
    for rid in ("immo:r:energie_incompatible_generateur_chauffage", "immo:r:auto.contradiction",
                "immo:r:auto.unite_absente", "immo:r:auto.correction_change_sens"):
        assert rid in ids


def test_ne_corrige_jamais_les_donnees(pack, fd):
    rel = expand({"parois": [{"id": "m", "type": "immo:c:mur", "epaisseur_structure": {"valeur": 20, "statut": "renseigne", "canal": "dicte"}}]}, fd)
    before = copy.deepcopy(rel)
    validate_releve(rel, pack, fd, fin_releve=False)
    assert rel == before


def test_niveaux_distincts(pack, fd):
    """Impossibilité (hors plage physique) ≠ inhabituel (hors plage plausible)."""
    def niveaux(v):
        rel = expand({"bien": {"hauteur_sous_plafond": [v, "m"]}}, fd)
        return {s["regle"]: s["niveau"] for s in validate_releve(rel, pack, fd, fin_releve=False)}
    assert niveaux(50).get("immo:r:auto.plage_physique") == "impossibilite"
    assert niveaux(5).get("immo:r:auto.plage_plausible") == "inhabituel"
    assert not niveaux(2.5)
