"""Chiffrement multi-couches et résolution du challenge.

Une « couche » est l'un des trois chiffrements : cesar, substitution,
transposition. L'ordre est donné dans l'ordre du CHIFFREMENT ; pour
déchiffrer, on retire les couches dans l'ordre inverse.
"""

import re

from . import analyse, cesar, substitution, transposition
from .utils import normaliser

ALIAS = {
    "c": "cesar", "cesar": "cesar", "césar": "cesar", "caesar": "cesar",
    "s": "substitution", "sub": "substitution", "substitution": "substitution",
    "t": "transposition", "trans": "transposition", "transposition": "transposition",
}


def lire_ordre(ordre) -> list[str]:
    """Accepte 'cesar,substitution,transposition', 'C S T', 'CST' ou une liste."""
    if isinstance(ordre, str):
        morceaux = [m for m in re.split(r"[\s,;>\-]+", ordre.strip()) if m]
        if len(morceaux) == 1 and len(morceaux[0]) > 1 and all(
                ch.lower() in "cst" for ch in morceaux[0]):
            morceaux = list(morceaux[0])
    else:
        morceaux = list(ordre)

    couches = []
    for m in morceaux:
        nom = ALIAS.get(m.lower())
        if nom is None:
            raise ValueError(f"Couche inconnue : {m!r} (attendu : cesar, substitution, transposition).")
        couches.append(nom)
    if not couches:
        raise ValueError("L'ordre des couches est vide.")
    return couches


def chiffrer_couches(message, ordre, k=None, cle_sub=None, mot_cle=None) -> str:
    texte = normaliser(message)
    for couche in lire_ordre(ordre):
        texte = _appliquer(couche, texte, k, cle_sub, mot_cle, chiffrer=True)
    return texte


def dechiffrer_couches(chiffre, ordre, k=None, cle_sub=None, mot_cle=None) -> str:
    texte = normaliser(chiffre)
    for couche in reversed(lire_ordre(ordre)):
        texte = _appliquer(couche, texte, k, cle_sub, mot_cle, chiffrer=False)
    return texte


def _appliquer(couche, texte, k, cle_sub, mot_cle, chiffrer):
    if couche == "cesar":
        if k is None:
            raise ValueError("Clé César manquante.")
        return cesar.chiffrer(texte, k) if chiffrer else cesar.dechiffrer(texte, k)
    if couche == "substitution":
        if not cle_sub:
            raise ValueError("Clé de substitution manquante.")
        return substitution.chiffrer(texte, cle_sub) if chiffrer else substitution.dechiffrer(texte, cle_sub)
    if not mot_cle:
        raise ValueError("Mot-clé de transposition manquant.")
    return transposition.chiffrer(texte, mot_cle) if chiffrer else transposition.dechiffrer(texte, mot_cle)


def resoudre(chiffre, ordre, cle_sub=None, mot_cle=None) -> list[tuple[int, str, float]]:
    """Force brute sur la clé César à travers toutes les couches.

    Pour chaque k de 1 à 25, on retire TOUTES les couches (dans l'ordre
    inverse du chiffrement) et on note la lisibilité du résultat.
    Renvoie les 25 candidats (k, texte, score), du plus lisible au moins lisible.
    """
    ordre = lire_ordre(ordre)
    candidats = []
    for k in range(1, 26):
        texte = normaliser(chiffre)
        bourrage = 0
        for couche in reversed(ordre):
            texte = _appliquer(couche, texte, k, cle_sub, mot_cle, chiffrer=False)
            if couche == "transposition":
                # Avec la bonne clé, le texte se termine ici par les X de bourrage.
                bourrage = len(texte) - len(texte.rstrip(transposition.BOURRAGE))
        # Sur un message court, les fréquences ne veulent rien dire :
        # le bourrage retrouvé est alors l'indice le plus fiable.
        bonus = 150 * min(bourrage, len(mot_cle or "") - 1) if bourrage else 0
        candidats.append((k, texte, analyse.score(texte) - bonus))
    return sorted(candidats, key=lambda c: c[2])


def chercher_flag(texte: str) -> list[str]:
    """Repère 'BSD' suivi de 8 lettres et le met au format BSD{XXXXXXXX}.

    Les accolades n'existent pas dans l'alphabet A-Z : dans le message
    clair, le flag apparaît donc comme BSDXXXXXXXX.
    """
    return [f"BSD{{{m}}}" for m in re.findall(r"(?=BSD([A-Z]{8}))", normaliser(texte))]
