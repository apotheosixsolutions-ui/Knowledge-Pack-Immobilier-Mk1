"""Langage d'expression restreint des règles et des obligations contextuelles.

Sous-ensemble de la syntaxe Python des expressions, vérifié par liste blanche de nœuds AST :
littéraux, booléens, comparaisons, arithmétique, expressions conditionnelles, listes/tuples/ensembles,
compréhensions et appels de FONCTIONS NOMMÉES fournies par l'environnement (aucun accès
d'attribut, aucun indice, aucune lambda, aucun nom commençant par « _ »).

Le langage est volontairement indépendant de Python : il peut être réimplémenté dans un autre
langage (Kotlin, Swift, Rust…) pour une application mobile — voir docs/contrat_integration.md.
"""
from __future__ import annotations

import ast
from functools import lru_cache

_ALLOWED = (
    ast.Expression, ast.BoolOp, ast.And, ast.Or, ast.UnaryOp, ast.Not, ast.USub, ast.UAdd,
    ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.FloorDiv,
    ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.In, ast.NotIn, ast.Is, ast.IsNot,
    ast.Call, ast.Name, ast.Load, ast.Store, ast.Constant, ast.List, ast.Tuple, ast.Set, ast.IfExp,
    ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.comprehension,
)

BUILTINS = {"len": len, "sum": sum, "min": min, "max": max, "abs": abs, "any": any, "all": all,
            "round": round, "sorted": sorted, "set": set, "list": list}


class ExprError(ValueError):
    pass


@lru_cache(maxsize=4096)
def compile_expr(src: str, allowed_names: frozenset[str]):
    try:
        tree = ast.parse(src, mode="eval")
    except SyntaxError as e:  # pragma: no cover - message
        raise ExprError(f"syntaxe invalide : {src!r} ({e.msg})") from None
    bound: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.comprehension):
            for t in ast.walk(node.target):
                if isinstance(t, ast.Name):
                    bound.add(t.id)
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED):
            raise ExprError(f"construction interdite ({type(node).__name__}) dans {src!r}")
        if isinstance(node, ast.Name):
            if node.id.startswith("_"):
                raise ExprError(f"nom interdit {node.id!r}")
            if node.id not in allowed_names and node.id not in bound and node.id not in ("True", "False", "None"):
                raise ExprError(f"nom inconnu {node.id!r} dans {src!r}")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ExprError(f"appel non nommé interdit dans {src!r}")
            if node.keywords:
                raise ExprError(f"arguments nommés interdits dans {src!r}")
        if isinstance(node, ast.Constant) and not isinstance(node.value, (str, int, float, bool, type(None))):
            raise ExprError(f"littéral interdit dans {src!r}")
    return compile(tree, "<regle>", "eval")


def evaluate(src: str, env: dict):
    names = frozenset(env) | frozenset(BUILTINS)
    code = compile_expr(src, names)
    # les générateurs ont leur propre portée : tout est passé en « globals »
    return eval(code, {"__builtins__": {}, **BUILTINS, **env})  # noqa: S307 — AST en liste blanche


def check(src: str, names: set[str]) -> None:
    """Vérifie statiquement une expression (utilisé par le validateur du pack)."""
    compile_expr(src, frozenset(names) | frozenset(BUILTINS))
