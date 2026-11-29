"""Évaluation de la « lisibilité » d'un texte en français.

Sert à classer automatiquement les 25 candidats d'une force brute :
le texte le plus proche du français obtient le score le plus bas.
"""

from .utils import ALPHABET

# Fréquences des lettres en français (en %, texte sans accents).
FREQUENCES_FR = {
    "A": 7.64, "B": 0.90, "C": 3.26, "D": 3.67, "E": 14.72, "F": 1.07,
    "G": 0.87, "H": 0.74, "I": 7.53, "J": 0.61, "K": 0.07, "L": 5.46,
    "M": 2.97, "N": 7.10, "O": 5.80, "P": 2.52, "Q": 1.36, "R": 6.69,
    "S": 7.95, "T": 7.24, "U": 6.31, "V": 1.84, "W": 0.05, "X": 0.43,
    "Y": 0.13, "Z": 0.33,
}

# Mots fréquents (3 lettres ou plus pour éviter les coïncidences).
MOTS_FREQUENTS = [
    "LES", "DES", "EST", "UNE", "QUE", "QUI", "DANS", "POUR", "PAS", "VOUS",
    "NOUS", "AVEC", "SONT", "VOTRE", "MESSAGE", "FLAG", "BSD", "BRAVO",
    "SECRET", "CLE", "TROIS", "COUCHE", "CHIFFRE",
]


def chi2(texte: str) -> float:
    """Écart du chi-deux entre les fréquences du texte et celles du français."""
    n = len(texte)
    if n == 0:
        return float("inf")
    total = 0.0
    for c in ALPHABET:
        attendu = FREQUENCES_FR[c] * n / 100
        observe = texte.count(c)
        total += (observe - attendu) ** 2 / attendu
    return total


def mots_trouves(texte: str) -> list[str]:
    return [m for m in MOTS_FREQUENTS if m in texte]


def score(texte: str) -> float:
    """Plus le score est bas, plus le texte ressemble à du français."""
    bonus = sum(len(m) * texte.count(m) for m in MOTS_FREQUENTS)
    return chi2(texte) - 10 * bonus
