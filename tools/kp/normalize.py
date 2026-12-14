"""Normalisation déterministe d'une transcription française et appariement au lexique.

Ce module ne devine rien :
- les nombres en toutes lettres sont convertis en chiffres, mais une suite ambiguë
  (« quatre seize quatre ») donne plusieurs nombres, jamais une somme ;
- une unité n'est attachée à un nombre que si elle est prononcée ou écrite ;
- une forme de *confusion* du lexique est signalée comme telle, jamais remplacée
  par sa cible ;
- les abréviations courtes (≤ 3 caractères, ou entièrement en majuscules) ne sont
  appariées qu'en respectant la casse, sur le texte d'origine.

Sans dépendance hors bibliothèque standard (PyYAML seulement pour charger le pack).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------- texte

def fold(s: str) -> str:
    """Minuscules sans accents, apostrophes et tirets normalisés (pour comparer)."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("’", "'").replace("‘", "'").replace("œ", "oe").replace("Œ", "oe")
    s = s.replace("‑", "-").replace("–", "-")
    return s.lower()


HESITATIONS = {"euh", "heu", "hum", "hmm", "bah", "ben", "euhm", "mmh"}
# Marqueurs d'autocorrection : la valeur qui suit remplace la précédente.
MARQUEURS_CORRECTION = [
    "non pardon", "pardon", "je corrige", "je rectifie", "correction", "non plutot", "plutot",
    "enfin non", "non non", "je veux dire", "ah non", "au temps pour moi", "autant pour moi", "rectification",
]
MARQUEURS_DOUTE = ["je crois", "il me semble", "peut-etre", "peut etre", "a priori", "a verifier", "a confirmer",
                   "je ne sais pas", "je sais pas", "on dirait", "probablement", "sans doute", "environ", "a peu pres"]

# ---------------------------------------------------------------------------- nombres

_UNITS = {"zero": 0, "un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7,
          "huit": 8, "neuf": 9}
_TEENS = {"dix": 10, "onze": 11, "douze": 12, "treize": 13, "quatorze": 14, "quinze": 15, "seize": 16}
_TENS = {"vingt": 20, "vingts": 20, "trente": 30, "quarante": 40, "cinquante": 50, "soixante": 60}
_NUMWORDS = set(_UNITS) | set(_TEENS) | set(_TENS) | {"cent", "cents", "mille", "et"}


class _Num:
    """Assemble une suite de mots-nombres ; `push` renvoie False si le mot ouvre un nouveau nombre."""

    def __init__(self) -> None:
        self.total = 0      # milliers
        self.cur = 0        # < 1000
        self.last = None    # type du dernier mot
        self.n = 0

    @property
    def value(self) -> int:
        return self.total + self.cur

    def push(self, w: str) -> bool:
        c, last = self.cur, self.last
        if w == "et":
            ok = last == "tens" and c % 10 == 0 and c % 100 in (20, 30, 40, 50, 60)
            if ok:
                self.last = "et"
            return ok
        if w in _UNITS:
            v = _UNITS[w]
            if self.n == 0:
                self.cur, self.last = v, "unit"
            elif last in ("tens", "et") and c % 10 == 0 and c % 100 not in (0, 80) or (last == "tens" and c % 100 == 80 and v):
                if last == "et" and v != 1:
                    return False
                self.cur += v; self.last = "unit"
            elif last == "teen" and c % 100 in (10, 70, 90) and v in (7, 8, 9):
                self.cur += v; self.last = "unit"
            elif last in ("cent", "mille") and v:
                self.cur += v; self.last = "unit"
            else:
                return False
        elif w in _TEENS:
            v = _TEENS[w]
            if self.n == 0 or last in ("cent", "mille"):
                self.cur += v
            elif last in ("tens", "et") and c % 100 in (60, 80) or (last == "et" and c % 100 == 60 and v == 11):
                self.cur += v
            else:
                return False
            self.last = "teen"
        elif w in _TENS:
            v = _TENS[w]
            if v == 20 and last == "unit" and c % 100 == 4 and c < 1000:
                self.cur += 76          # quatre-vingt(s)
            elif self.n == 0 or last in ("cent", "mille"):
                self.cur += v
            else:
                return False
            self.last = "tens"
        elif w in ("cent", "cents"):
            if self.n == 0:
                self.cur = 100
            elif last in ("unit", "teen") and (2 <= c <= 9 or (11 <= c <= 19 and not self.total)):
                self.cur = c * 100      # « deux cents », « dix-neuf cent » (= 1900)
            elif last == "mille":
                self.cur = 100
            else:
                return False
            self.last = "cent"
        elif w == "mille":
            if self.total:
                return False
            self.total = (c or 1) * 1000
            self.cur = 0
            self.last = "mille"
        else:
            return False
        self.n += 1
        return True


_TOKEN = re.compile(r"\d+(?:[.,]\d+)?|[A-Za-zÀ-ÖØ-öø-ÿœŒ²³]+(?:'[A-Za-zÀ-ÖØ-öø-ÿ]+)?|[^\sA-Za-z0-9]")


def _split_words(text: str) -> list[str]:
    return _TOKEN.findall(text.replace("-", " "))


def words_to_numbers(text: str) -> str:
    """Convertit les nombres en toutes lettres. « deux virgule cinq » → 2.5 ;
    « cent vingt par cent quarante » → « 120 par 140 » ; « quatre seize quatre » → « 4 16 4 »."""
    toks = _split_words(text)
    out: list[str] = []
    i = 0
    while i < len(toks):
        t = toks[i]
        f = fold(t)
        if f in _NUMWORDS and f != "et" and not (f in ("un", "une") and not _next_is_num(toks, i)):
            nums, i = _read_run(toks, i)
            # partie décimale : « virgule » / « point » suivi d'un nombre
            if i + 1 < len(toks) and fold(toks[i]) in ("virgule", "point") and (fold(toks[i + 1]) in _NUMWORDS or toks[i + 1].isdigit()):
                j, zeros, rest = i + 1, "", []
                while j < len(toks) and fold(toks[j]) == "zero":
                    zeros += "0"
                    j += 1
                if j < len(toks) and toks[j].isdigit():
                    dec, j = toks[j], j + 1
                elif j < len(toks) and fold(toks[j]) in _NUMWORDS:
                    dnums, j = _read_run(toks, j)
                    dec, rest = (str(dnums[0]), dnums[1:]) if dnums else ("", [])
                else:
                    dec = ""
                if zeros or dec:
                    nums[-1] = f"{nums[-1]}.{zeros}{dec}"
                    nums.extend(rest)
                    i = j
            out.extend(str(x) for x in nums)
            continue
        if re.fullmatch(r"\d+,\d+", t):
            t = t.replace(",", ".")
        out.append(t)
        i += 1
    s = " ".join(out)
    s = re.sub(r"\s+([,.;:!?)])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s*'\s*", "'", s)
    return s


def _next_is_num(toks: list[str], i: int) -> bool:
    """« un » / « une » n'est un nombre que suivi d'une unité, d'un nombre ou de « virgule »."""
    if i + 1 >= len(toks):
        return False
    n = fold(toks[i + 1])
    return n in _NUMWORDS or n in ("virgule", "mille", "cent") or n in _UNIT_WORDS_FIRST


def _read_run(toks: list[str], i: int) -> tuple[list, int]:
    nums: list = []
    acc = _Num()
    while i < len(toks):
        f = fold(toks[i])
        if f not in _NUMWORDS:
            break
        if f == "et" and not (i + 1 < len(toks) and fold(toks[i + 1]) in ("un", "une", "onze")):
            break
        if not acc.push(f):
            if acc.n:
                nums.append(acc.value)
            acc = _Num()
            if not acc.push(f):
                break
        i += 1
    if acc.n:
        nums.append(acc.value)
    return nums, i


# ---------------------------------------------------------------------------- unités

_UNIT_PATTERNS = [
    (r"m(?:e|è)tres?\s+carr(?:e|é)s?|m2|m²", "m2"),
    (r"m(?:e|è)tres?\s+cubes?|m3|m³", "m3"),
    (r"centim(?:e|è)tres?|cm", "cm"),
    (r"millim(?:e|è)tres?|mm", "mm"),
    (r"kilowatts?[\s-]?heures?|kwh", "kWh"),
    (r"kilowatts?|kw", "kW"),
    (r"watts?\s+par\s+m(?:e|è)tre\s+carr(?:e|é)\s+kelvin|w/m2k|w/m²k|w/m2\.k", "W/m2K"),
    (r"watts?|w", "W"),
    (r"litres?|l", "L"),
    (r"degr(?:e|é)s?\s+celsius|°c", "degC"),
    (r"degr(?:e|é)s?|°", "deg"),
    (r"pour\s*cents?|%", "pct"),
    (r"m(?:e|è)tres?|m", "m"),
    (r"ans", "an"),
]
_UNIT_WORDS_FIRST = {"metre", "metres", "centimetre", "centimetres", "millimetre", "millimetres", "kilowatt",
                     "kilowatts", "watt", "watts", "litre", "litres", "degre", "degres", "pour"}
_QTY = re.compile(
    r"(?<![\w.])(?P<num>\d+(?:\.\d+)?)(?:\s*(?P<unit>" + "|".join(p for p, _ in _UNIT_PATTERNS) + r"))?(?![\w²³])",
    re.IGNORECASE,
)
_DIM = re.compile(r"(?<![\w.])(?P<a>\d+(?:\.\d+)?)\s*(?:par|x|×|sur)\s*(?P<b>\d+(?:\.\d+)?)(?:\s*(?P<unit>cm|mm|m|centim(?:e|è)tres?|millim(?:e|è)tres?|m(?:e|è)tres?))?(?![\w])", re.IGNORECASE)


def unit_code(s: str | None) -> str | None:
    if not s:
        return None
    for pat, code in _UNIT_PATTERNS:
        if re.fullmatch(pat, s.strip(), re.IGNORECASE):
            return code
    return None


@dataclass
class Quantite:
    valeur: float
    unite: str | None
    extrait: str
    debut: int
    fin: int

    def as_dict(self) -> dict:
        d = {"valeur": self.valeur, "unite": self.unite, "extrait": self.extrait}
        if self.unite is None:
            d["statut"] = "a_confirmer"
            d["note"] = "unité non prononcée : ne pas convertir"
        return d


def quantities(text_num: str) -> list[Quantite]:
    """Repère les nombres (texte déjà passé par `words_to_numbers`) et l'unité prononcée éventuelle."""
    out = []
    for m in _QTY.finditer(text_num):
        v = float(m.group("num"))
        out.append(Quantite(int(v) if v.is_integer() else v, unit_code(m.group("unit")), m.group(0), m.start(), m.end()))
    return out


def dimensions(text_num: str) -> list[dict]:
    """« 120 par 140 » → largeur × hauteur (unité seulement si prononcée)."""
    return [{"a": float(m.group("a")), "b": float(m.group("b")), "unite": unit_code(m.group("unit")), "extrait": m.group(0)}
            for m in _DIM.finditer(text_num)]


# ---------------------------------------------------------------------------- nettoyage

def strip_hesitations(text: str) -> str:
    toks = re.split(r"(\s+)", text)
    keep = [t for t in toks if fold(t.strip(",.;")) not in HESITATIONS]
    s = "".join(keep)
    s = re.sub(r"\b(\w+)(\s+\1\b)+", r"\1", s, flags=re.IGNORECASE)   # répétitions « le le »
    s = re.sub(r"\s{2,}", " ", s)
    s = re.sub(r"\s+([,.;])", r"\1", s)
    s = re.sub(r"([,.;])\1+", r"\1", s)
    return s.strip(" ,")


def markers(text: str) -> dict:
    f = fold(text)
    def find(lst):
        hits = []
        for m in sorted(lst, key=len, reverse=True):
            for x in re.finditer(r"(?<!\w)" + re.escape(m) + r"(?!\w)", f):
                if not any(a <= x.start() < b for a, b, _ in hits):
                    hits.append((x.start(), x.end(), m))
        return sorted(hits)
    return {"correction": find(MARQUEURS_CORRECTION), "doute": find(MARQUEURS_DOUTE)}


def normalize(text: str) -> dict:
    """Chaîne complète : hésitations retirées, nombres convertis, quantités et marqueurs repérés."""
    clean = strip_hesitations(text)
    num = words_to_numbers(clean)
    return {
        "original": text,
        "texte": num,
        "quantites": [q.as_dict() for q in quantities(num)],
        "dimensions": dimensions(num),
        "marqueurs": {k: [m for _, _, m in v] for k, v in markers(num).items()},
    }


# ---------------------------------------------------------------------------- lexique

def _fold_char(c: str) -> str:
    if c in "-/":
        return " "                      # « air/eau », « air-eau », « air eau » : même forme
    d = "".join(x for x in unicodedata.normalize("NFD", c) if unicodedata.category(x) != "Mn").lower()
    return d if len(d) == 1 else c.lower()


def fold_same_length(s: str) -> str:
    """Comme `fold`, mais caractère pour caractère (les positions restent celles du texte d'origine)."""
    return "".join(_fold_char(c) for c in s.replace("’", "'").replace("‘", "'"))


@dataclass
class Match:
    debut: int
    fin: int
    forme: str
    terme: str
    concept: str | None
    type: str            # terme | synonyme | abreviation | orthographe | orale | confusion
    origine: str | None
    cible: str | None = None
    change_sens: bool | None = None
    risque: str | None = None
    note: str | None = None
    alertes: list = field(default_factory=list)   # autres lectures possibles de la même forme
    ambigu: bool = False                          # homographe (ex. « est » verbe / orientation)

    def as_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if not (v is None or v is False or v == [])}


@dataclass
class LexiconMatcher:
    """Appariement par plus long motif, bornes de mots.

    - Les formes sensibles à la casse (≤ 3 caractères ou sigles en majuscules) sont cherchées
      sur le texte d'origine, les autres sans casse ni accents.
    - À longueur égale, une forme exacte (terme, synonyme, abréviation, variante) l'emporte sur
      une forme de *confusion* ; la confusion est alors jointe en `alertes` (« pourrait être … »).
    - Une forme trouvée seulement comme confusion est rapportée avec type « confusion » et sa cible :
      elle n'est jamais remplacée.
    - Les homographes déclarés dans le lexique (confusion écrite « « est » (verbe être) ») sont
      marqués `ambigu`.
    """
    entries: list[tuple[str, bool, dict]] = field(default_factory=list)
    homographes: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_terms(cls, terms: dict | list, niveaux: set[str] | None = None) -> "LexiconMatcher":
        lm = cls()
        items = terms.values() if isinstance(terms, dict) else terms
        for t in items:
            if niveaux and t.get("niveau") not in niveaux:
                continue
            base = {"terme": t["id"], "concept": t.get("concept")}
            lm._add(t["terme"], {**base, "type": "terme", "origine": None})
            for key, typ in (("synonymes", "synonyme"), ("abreviations", "abreviation"),
                             ("variantes_orthographiques", "orthographe"), ("variantes_orales", "orale")):
                for v in t.get(key, []) or []:
                    lm._add(v["forme"], {**base, "type": typ, "origine": v.get("origine")})
            for c in t.get("confusions", []) or []:
                h = re.match(r"«\s*(.+?)\s*»", c["forme"])
                if h:
                    lm.homographes[fold_same_length(h.group(1))] = c.get("note") or c["forme"]
                    continue
                lm._add(c["forme"], {**base, "type": "confusion", "origine": c.get("origine"), "cible": c.get("cible"),
                                     "change_sens": c.get("change_sens"), "risque": c.get("risque"), "note": c.get("note")})
        lm.entries.sort(key=lambda e: (-len(e[0]), e[2]["type"] == "confusion"))
        return lm

    # Mots outils trop fréquents pour être signalés comme confusions à chaque occurrence
    # (ex. « sur » pour « sud ») : la confusion reste documentée dans le lexique.
    CONFUSIONS_IGNOREES = {"sur", "est", "a", "à", "de", "le", "la", "les", "et", "ou", "en", "un", "une", "air"}

    @staticmethod
    def _case_sensitive(form: str) -> bool:
        """Sigles et abréviations contenant une majuscule (DV, VR, N, ITE) : casse respectée."""
        return any(c.isupper() for c in form)

    @staticmethod
    def _pattern(form: str, cs: bool) -> str:
        """Forme → motif ; pluriel simple (s/x) toléré sur chaque mot alphabétique de 3 lettres et plus."""
        if cs:
            return r"(?<![\w])" + re.escape(form) + r"(?![\w])"
        words = form.split(" ")
        parts = [re.escape(w) + ("(?:s|x)?" if len(w) >= 3 and w[-1].isalpha() and w[-1] not in "sx" else "")
                 for w in words]
        return r"(?<![\w])" + r"\s+".join(parts) + r"(?![\w])"

    def _add(self, form: str, info: dict) -> None:
        form = re.sub(r"\s*\(.*?\)\s*", " ", form).strip()     # « VR (volet roulant) » → « VR »
        if not form or "«" in form:
            return
        if info["type"] == "confusion" and fold(form) in self.CONFUSIONS_IGNOREES:
            return
        cs = self._case_sensitive(form)
        key = form if cs else re.sub(r"\s+", " ", fold_same_length(form)).strip()
        self.entries.append((key, cs, {**info, "forme": form, "_re": re.compile(self._pattern(key, cs))}))

    def match(self, text: str) -> list[Match]:
        folded = fold_same_length(text)
        owner: dict[int, Match] = {}
        spans: dict[tuple[int, int], Match] = {}
        out: list[Match] = []
        for form, cs, info in self.entries:
            hay = text if cs else folded
            for m in info["_re"].finditer(hay):
                a, b = m.start(), m.end()
                same = spans.get((a, b))
                if same is not None:
                    if info["terme"] != same.terme and (info["type"] == "confusion" or same.type == "confusion"):
                        alt = {"terme": info["terme"], "concept": info.get("concept"), "type": info["type"]}
                        if info["type"] == "confusion":
                            alt.update({"risque": info.get("risque"), "change_sens": info.get("change_sens")})
                        if alt not in same.alertes:
                            same.alertes.append(alt)
                    continue
                if any(k in owner for k in range(a, b)):
                    continue
                mt = Match(a, b, text[a:b], **{k: v for k, v in info.items() if k not in ("forme", "_re")})
                if folded[a:b] in self.homographes:
                    mt.ambigu = True
                    mt.note = (mt.note + " ; " if mt.note else "") + self.homographes[folded[a:b]]
                for k in range(a, b):
                    owner[k] = mt
                spans[(a, b)] = mt
                out.append(mt)
        return sorted(out, key=lambda x: x.debut)


def hotwords(terms: dict | list, niveaux: set[str] | None = None) -> list[str]:
    """Formes à injecter comme mots favorisés dans un moteur ASR (termes marqués hotword + leurs variantes
    sources ou d'usage ; jamais les formes de confusion)."""
    out = set()
    for t in (terms.values() if isinstance(terms, dict) else terms):
        if not t.get("hotword") or (niveaux and t.get("niveau") not in niveaux):
            continue
        out.add(t["terme"])
        for key in ("synonymes", "abreviations"):
            for v in t.get(key, []) or []:
                if v.get("origine") in ("source_officielle", "usage_professionnel_non_source", "observe_terrain"):
                    out.add(re.sub(r"\s*\(.*?\)\s*", " ", v["forme"]).strip())
    return sorted(out, key=lambda s: (fold(s), s))
