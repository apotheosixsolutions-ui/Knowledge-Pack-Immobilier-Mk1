"""Recherche locale légère et sélection de contexte sous budget de jetons.

- BM25 (Okapi, k1 = 1,2, b = 0,75) sur les fiches de la base documentaire, sans dépendance.
- Bonus de concepts : les concepts reconnus dans la requête (via le lexique) et leurs ancêtres
  augmentent le score des fiches qui les déclarent.
- `select_context` assemble, pour une dictée ou une question, un contexte borné : noyau d'instructions,
  termes reconnus (définition courte, alertes), résumés de fiches, règles applicables.

Le nombre de jetons est ESTIMÉ (caractères / 3,5 pour le français, arrondi supérieur) : chaque
modèle a son propre découpage, la marge est à régler par l'intégrateur.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field

from .normalize import LexiconMatcher, fold

STOP = set("""a au aux avec ce ces cet cette d dans de des du elle en est et il ils je l la le les leur lui
ma mais me mes moi mon n ne nos notre nous on ou par pas pour qu que qui s sa se ses si son sont sur ta te
tes toi ton tu un une vos votre vous y c ca etre avoir fait faire plus tout tous toute toutes""".split())


def tokens(text: str) -> list[str]:
    out = []
    for w in re.findall(r"[a-z0-9²]+", fold(text)):
        if w in STOP or len(w) < 2 and not w.isdigit():
            continue
        if len(w) > 4 and w.endswith(("s", "x")) and not w.endswith(("ss", "us")):
            w = w[:-1]                      # pluriel simple
        out.append(w)
    return out


def estimate_tokens(text: str) -> int:
    return math.ceil(len(text) / 3.5)


@dataclass
class BM25:
    docs: list[dict]
    k1: float = 1.2
    b: float = 0.75
    tf: list[Counter] = field(default_factory=list)
    df: Counter = field(default_factory=Counter)
    avgdl: float = 0.0

    @classmethod
    def build(cls, docs: list[dict], text_of) -> "BM25":
        idx = cls(docs)
        for d in docs:
            c = Counter(tokens(text_of(d)))
            idx.tf.append(c)
            idx.df.update(c.keys())
        idx.avgdl = sum(sum(c.values()) for c in idx.tf) / max(1, len(idx.tf))
        return idx

    def scores(self, query: str) -> list[float]:
        q = tokens(query)
        n = len(self.docs)
        out = []
        for c in self.tf:
            dl = sum(c.values())
            s = 0.0
            for w in q:
                if w not in c:
                    continue
                idf = math.log(1 + (n - self.df[w] + 0.5) / (self.df[w] + 0.5))
                f = c[w]
                s += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
            out.append(s)
        return out


def kb_text(e: dict) -> str:
    """Texte indexé : titre et mots-clés pondérés (répétés), résumé, corps."""
    return " ".join([e.get("titre", "")] * 3 + [" ".join(e.get("mots_cles", []))] * 2
                    + [e.get("resume", ""), e.get("_corps", e.get("corps", ""))])


@dataclass
class Retriever:
    pack: object                      # kp.pack.Pack, ou objet équivalent issu d'un build
    kb: list[dict]
    index: BM25
    matcher: LexiconMatcher
    concept_bonus: float = 1.5

    @classmethod
    def from_pack(cls, pack, niveaux: set[str] | None = None) -> "Retriever":
        kb = [e for e in pack.kb.values() if not niveaux or e.get("niveau", "etendu") in niveaux]
        kb.sort(key=lambda e: e["id"])
        return cls(pack, kb, BM25.build(kb, kb_text), LexiconMatcher.from_terms(pack.terms))

    def concepts_of(self, text: str) -> set[str]:
        out = set()
        for m in self.matcher.match(text):
            if m.concept and m.type != "confusion" and not m.ambigu:
                out.add(m.concept)
                out.update(self.pack.ancestors(m.concept))
        return out

    def search(self, query: str, k: int = 5) -> list[tuple[float, dict]]:
        base = self.index.scores(query)
        qc = self.concepts_of(query)
        res = []
        for s, e in zip(base, self.kb):
            ec = set(e.get("concepts", []))
            bonus = self.concept_bonus * len(ec & qc)
            if s + bonus > 0:
                res.append((round(s + bonus, 4), e))
        res.sort(key=lambda x: (-x[0], x[1]["id"]))
        return res[:k]


# ---------------------------------------------------------------------------- sélection de contexte

def _term_line(pack, tid: str, alertes: list) -> str:
    t = pack.terms[tid]
    d = pack.definition_of_term(t) or ""
    d = d.split(". ")[0].rstrip(".")
    line = f"- {t['terme']}" + (f" : {d}" if d else "")
    for a in alertes:
        other = pack.terms.get(a["terme"], {}).get("terme", a["terme"])
        if a.get("change_sens"):
            line += f" [attention : peut être confondu avec « {other} », sens différent]"
    return line


def select_context(text: str, retriever: Retriever, budget: int = 1200, rules: list[dict] | None = None,
                   core: str = "", k_kb: int = 3) -> dict:
    """Contexte borné pour un petit modèle. Ordre de priorité : noyau, alertes de confusion,
    termes reconnus, résumés de fiches, règles. S'arrête dès que le budget est atteint."""
    pack = retriever.pack
    parts: list[tuple[str, str]] = []
    used = 0

    def add(kind: str, s: str) -> bool:
        nonlocal used
        n = estimate_tokens(s) + 1
        if used + n > budget:
            return False
        parts.append((kind, s))
        used += n
        return True

    if core:
        add("noyau", core.strip())
    matches = retriever.matcher.match(text)
    seen = set()
    alert_lines, term_lines = [], []
    for m in matches:
        if m.type == "confusion":
            cible = pack.terms.get(m.cible, {}).get("terme", m.cible) if m.cible else None
            alert_lines.append(f"- « {m.forme} » : transcription possible de « {pack.terms[m.terme]['terme']} »"
                               + (f" (ou « {cible} »)" if cible else "") + " ; à confirmer, ne pas corriger en silence.")
            continue
        if m.ambigu:
            alert_lines.append(f"- « {m.forme} » : {m.note}")
        if m.terme in seen:
            continue
        seen.add(m.terme)
        term_lines.append(_term_line(pack, m.terme, m.alertes))
    if alert_lines:
        add("alertes", "Alertes de transcription :\n" + "\n".join(dict.fromkeys(alert_lines)))
    if term_lines:
        block = ["Termes reconnus :"]
        for ln in term_lines:
            if estimate_tokens("\n".join(block + [ln])) + used > budget:
                break
            block.append(ln)
        if len(block) > 1:
            add("termes", "\n".join(block))
    for score, e in retriever.search(text, k=k_kb):
        if not add("kb", f"Fiche « {e['titre']} » ({e['id']}) : {e['resume']}"):
            break
    if rules:
        concepts = retriever.concepts_of(text)
        for r in rules:
            if concepts & set(r.get("concepts", [])):
                if not add("regle", f"Contrôle : {r['titre']}"):
                    break
    return {"jetons_estimes": used, "budget": budget, "parties": [{"type": k, "texte": s} for k, s in parts],
            "texte": "\n\n".join(s for _, s in parts)}
