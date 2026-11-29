"""Chiffrement de César.

Convention : C = (M + k) mod 26, avec A = 0, ..., Z = 25.
"""

from .utils import indice, lettre, normaliser


def chiffrer(message: str, k: int) -> str:
    """Décale chaque lettre de k positions vers la droite."""
    return "".join(lettre(indice(c) + k) for c in normaliser(message))


def dechiffrer(chiffre: str, k: int) -> str:
    """Opération inverse : M = (C - k) mod 26."""
    return chiffrer(chiffre, -k)


def force_brute(chiffre: str) -> list[tuple[int, str]]:
    """Teste les 25 clés possibles (k = 1 à 25).

    Renvoie la liste des couples (k, texte déchiffré).
    """
    return [(k, dechiffrer(chiffre, k)) for k in range(1, 26)]
