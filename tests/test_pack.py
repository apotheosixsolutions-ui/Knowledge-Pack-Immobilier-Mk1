import subprocess
import sys
from pathlib import Path

from kp.evaluate import eval_pack, load_cases
from kp.retrieve import Retriever, estimate_tokens, select_context

ROOT = Path(__file__).resolve().parents[1]


def test_validation_complete():
    r = subprocess.run([sys.executable, str(ROOT / "tools/kp/validate.py"), "-q"], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr


def test_recherche(pack):
    retr = Retriever.from_pack(pack)
    assert retr.search("modules photovoltaïques sans facture", 1)[0][1]["id"] == "immo:kb:photovoltaique_saisie"
    assert retr.search("PAC air air clim", 1)[0][1]["id"] == "immo:kb:pac_air_air_climatisation"


def test_budget_contexte(pack):
    retr = Retriever.from_pack(pack)
    ctx = select_context("Fenêtre PVC DV argon, VMC hygro B, PAC air eau, ITE dix centimètres", retr, budget=300)
    assert ctx["jetons_estimes"] <= 300
    assert estimate_tokens(ctx["texte"]) <= 300


def test_corpus_test_aucun_signalement_interdit(pack):
    res = eval_pack(pack, load_cases(pack, "test"), "test")
    assert res["signalements_interdits_presents"] == 0
    assert res["releves_attendus_invalides"] == 0


def test_corpus_jamais_presente_comme_reel(pack):
    assert all(c["origine"] == "synthetique_test" for c in pack.testcases.values())
