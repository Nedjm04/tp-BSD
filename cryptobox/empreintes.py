"""Empreintes SHA-256 (TP 3, partie B).

Ici le sujet demande la bibliothèque standard : on utilise hashlib.
"""

import hashlib
import itertools

from .utils import ALPHABET

TAILLE_BLOC = 64 * 1024  # un fichier est lu par morceaux de 64 Kio


def sha256_texte(texte: str) -> str:
    """Empreinte SHA-256 d'un texte (encodé en UTF-8), en hexadécimal."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin: str) -> str:
    """Empreinte SHA-256 d'un fichier, lu en binaire par blocs (marche aussi pour un gros fichier)."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(TAILLE_BLOC), b""):
            h.update(bloc)
    return h.hexdigest()


def comparer_fichiers(chemin1: str, chemin2: str) -> tuple:
    """Renvoie (identiques, empreinte1, empreinte2)."""
    h1, h2 = sha256_fichier(chemin1), sha256_fichier(chemin2)
    return h1 == h2, h1, h2


def retrouver_mot_de_passe(empreinte: str, longueur: int = 4, alphabet: str = ALPHABET):
    """Force brute : essaie AAAA, AAAB ... ZZZZ et renvoie (mot, nb_essais) ou (None, nb_essais)."""
    cible = empreinte.strip().lower()
    essais = 0
    for lettres in itertools.product(alphabet, repeat=longueur):
        essais += 1
        mot = "".join(lettres)
        if sha256_texte(mot) == cible:
            return mot, essais
    return None, essais
