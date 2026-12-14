import pytest

from kp.normalize import LexiconMatcher, normalize, words_to_numbers


@pytest.mark.parametrize("src,exp", [
    ("cent vingt par cent quarante", "120 par 140"),
    ("double vitrage quatre seize quatre", "double vitrage 4 16 4"),
    ("deux virgule cinq mètres", "2.5 mètres"),
    ("quatre-vingt-dix-sept", "97"),
    ("soixante et onze", "71"),
    ("mille neuf cent soixante-quinze", "1975"),
    ("dix-neuf cent soixante", "1960"),
    ("deux mille vingt-trois", "2023"),
    ("zéro virgule zéro cinq", "0.05"),
    ("une fenêtre", "une fenêtre"),
    ("trois cents", "300"),
    ("l'isolant fait 12,5 cm", "l'isolant fait 12.5 cm"),
])
def test_nombres(src, exp):
    assert words_to_numbers(src) == exp


def test_unite_non_prononcee_jamais_inventee():
    r = normalize("mur de vingt, isolant dix centimètres")
    q = r["quantites"]
    assert q[0]["valeur"] == 20 and q[0]["unite"] is None and q[0]["statut"] == "a_confirmer"
    assert q[1] == {"valeur": 10, "unite": "cm", "extrait": "10 centimètres"}


def test_marqueurs():
    r = normalize("plancher haut, euh, non pardon plancher bas, je crois")
    assert "non pardon" in r["marqueurs"]["correction"]
    assert "je crois" in r["marqueurs"]["doute"]
    assert "euh" not in r["texte"]


def test_confusion_jamais_remplacee(pack):
    lm = LexiconMatcher.from_terms(pack.terms)
    ms = {m.forme: m for m in lm.match("VMC hygro B, isolation ITE")}
    # la forme exacte l'emporte, la lecture concurrente est jointe en alerte
    assert ms["hygro B"].terme == "immo:t:vmc_hygro_b"
    assert any(a["terme"] == "immo:t:vmc_hygro_a" for a in ms["hygro B"].alertes)
    assert ms["ITE"].terme == "immo:t:ite"
    assert any(a["terme"] == "immo:t:iti" for a in ms["ITE"].alertes)


def test_homographe_est(pack):
    lm = LexiconMatcher.from_terms(pack.terms)
    est = [m for m in lm.match("la façade est isolée") if m.forme == "est"]
    assert est and est[0].ambigu


def test_casse_et_pluriel(pack):
    lm = LexiconMatcher.from_terms(pack.terms)
    found = {m.terme for m in lm.match("Murs en parpaing, 200 litres, PAC air-eau")}
    assert {"immo:t:mur", "immo:t:parpaing", "immo:t:litre", "immo:t:pac_air_eau"} <= found
    # abréviation en majuscules : casse respectée (« dv » minuscule n'est pas « DV »)
    assert "immo:t:double_vitrage" not in {m.terme for m in lm.match("le dv")}
