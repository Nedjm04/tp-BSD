"""Outils communs : alphabet et normalisation du texte.

Convention du TP : on ne travaille qu'avec les lettres majuscules A à Z,
sans espaces, sans accents, sans ponctuation.
"""

import unicodedata

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def normaliser(texte: str) -> str:
    """Met un texte au format du TP : majuscules A-Z uniquement.

    - les accents sont retirés (é -> E, ç -> C, ...)
    - les ligatures sont développées (œ -> OE, æ -> AE)
    - tout ce qui n'est pas une lettre (espaces, chiffres, ponctuation) est supprimé
    """
    texte = (texte.replace("œ", "oe").replace("Œ", "OE")
                  .replace("æ", "ae").replace("Æ", "AE"))
    decompose = unicodedata.normalize("NFD", texte)
    sans_accents = "".join(c for c in decompose if unicodedata.category(c) != "Mn")
    return "".join(c for c in sans_accents.upper() if c in ALPHABET)


def indice(lettre: str) -> int:
    """Position d'une lettre dans l'alphabet : A -> 0, ..., Z -> 25."""
    return ord(lettre) - ord("A")


def lettre(i: int) -> str:
    """Lettre correspondant à une position (modulo 26) : 0 -> A, 27 -> B."""
    return ALPHABET[i % 26]
