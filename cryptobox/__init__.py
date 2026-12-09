"""CryptoBox : boîte à outils de cryptographie classique (TP BSD).

Brique 1 : César, substitution, transposition par colonnes, multi-couches.
Brique 2 : Vigenère (chiffrer, déchiffrer) et casseur de Vigenère.
Brique 3 : RSA jouet codé à la main et empreintes SHA-256 (hashlib).
Aucune bibliothèque de cryptographie n'est utilisée, sauf hashlib pour SHA-256 (demandé par le sujet).
"""

from . import analyse, cesar, couches, empreintes, rsa, substitution, transposition, vigenere
from .utils import normaliser

__all__ = ["analyse", "cesar", "couches", "empreintes", "rsa", "substitution", "transposition", "vigenere",
           "normaliser"]
__version__ = "3.0.0"
