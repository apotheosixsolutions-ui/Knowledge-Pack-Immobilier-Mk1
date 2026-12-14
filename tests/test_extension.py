import shutil
from pathlib import Path

import pytest
import yaml

from kp.pack import ExtensionError, apply_extension, load_pack

ROOT = Path(__file__).resolve().parents[1]
TPL = ROOT / "extensions" / "_template"


def _ext(tmp_path, termes=None, surcharges=None, etend=None):
    d = tmp_path / "ext"
    shutil.copytree(TPL, d)
    if termes is not None:
        (d / "lexicon" / "termes.yaml").write_text(yaml.safe_dump({"termes": termes}, allow_unicode=True), encoding="utf-8")
    m = yaml.safe_load((d / "pack.yaml").read_text(encoding="utf-8"))
    if surcharges is not None:
        m["surcharges"] = surcharges
    if etend is not None:
        m["etend"] = etend
    (d / "pack.yaml").write_text(yaml.safe_dump(m, allow_unicode=True), encoding="utf-8")
    return d


def test_gabarit_vide_ne_change_rien():
    p = load_pack()
    n = (len(p.terms), len(p.rules), len(p.kb))
    apply_extension(p, TPL)
    assert (len(p.terms), len(p.rules), len(p.kb)) == n


def test_complement_et_surcharge_traces(tmp_path):
    d = _ext(tmp_path, termes=[
        {"id": "cab:t:c1", "complete": "immo:t:parpaing", "terme": "parpaing", "categorie": "enveloppe",
         "concept": "immo:c:mur_bloc_beton_creux", "niveau": "noyau", "sources": [{"id": "src:redaction-kp"}],
         "variantes_orales": [{"forme": "forme réelle", "origine": "observe_terrain"}]}],
        surcharges=[{"cible": "immo:r:puissance_individuelle_elevee", "champ": "niveau", "valeur": "inhabituel", "justification": "essai"}])
    p = load_pack()
    before = len(p.terms["immo:t:parpaing"].get("variantes_orales", []))
    apply_extension(p, d)
    assert len(p.terms["immo:t:parpaing"]["variantes_orales"]) == before + 1
    assert p.rules["immo:r:puissance_individuelle_elevee"]["niveau"] == "inhabituel"
    assert p.surcharges[0]["avant"] == "anomalie_probable"


@pytest.mark.parametrize("kw", [
    {"termes": [{"id": "immo:t:mur", "terme": "mur", "categorie": "x", "concept": "immo:c:mur", "niveau": "noyau", "sources": [{"id": "src:redaction-kp"}]}]},
    {"surcharges": [{"cible": "immo:r:puissance_individuelle_elevee", "champ": "niveau", "valeur": "x", "justification": ""}]},
    {"etend": [{"pack": "immobilier", "version_min": "9.0.0"}]},
])
def test_refus(tmp_path, kw):
    with pytest.raises(ExtensionError):
        apply_extension(load_pack(), _ext(tmp_path, **kw))
