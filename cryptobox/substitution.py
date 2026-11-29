"""Chiffrement par substitution mono-alphabétique.

La clé est un alphabet de 26 lettres : A est remplacé par la 1re lettre
de la clé, B par la 2e, etc.
"""

from .utils import ALPHABET, normaliser


def valider_cle(cle: str) -> str:
    """Vérifie que la clé contient exactement les 26 lettres, une seule fois chacune."""
    cle = normaliser(cle)
    if len(cle) != 26:
        raise ValueError(f"La clé doit contenir 26 lettres (elle en contient {len(cle)}).")
    manquantes = sorted(set(ALPHABET) - set(cle))
    if manquantes:
        raise ValueError("La clé doit contenir chaque lettre une seule fois. "
                         f"Lettres absentes : {''.join(manquantes)}.")
    return cle


def chiffrer(message: str, cle: str) -> str:
    """Remplace chaque lettre du message par la lettre de même rang dans la clé."""
    cle = valider_cle(cle)
    table = {ALPHABET[i]: cle[i] for i in range(26)}
    return "".join(table[c] for c in normaliser(message))


def dechiffrer(chiffre: str, cle: str) -> str:
    """Utilise la table inverse : la i-ème lettre de la clé redevient la i-ème lettre de l'alphabet."""
    cle = valider_cle(cle)
    inverse = {cle[i]: ALPHABET[i] for i in range(26)}
    return "".join(inverse[c] for c in normaliser(chiffre))
