"""CryptoBox : boîte à outils de cryptographie classique (TP BSD).

Brique 1 : César, substitution, transposition par colonnes, multi-couches.
Brique 2 : Vigenère (chiffrer, déchiffrer) et casseur de Vigenère.
Aucune bibliothèque de cryptographie n'est utilisée.
"""

from . import analyse, cesar, couches, substitution, transposition, vigenere
from .utils import normaliser

__all__ = ["analyse", "cesar", "couches", "substitution", "transposition", "vigenere",
           "normaliser"]
__version__ = "2.0.0"
