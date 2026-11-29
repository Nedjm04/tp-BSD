"""Transposition par colonnes avec un mot-clé.

Convention du TP :
1. on écrit le message en lignes sous le mot-clé ; la dernière ligne est
   complétée par des X ;
2. on numérote les colonnes dans l'ordre alphabétique des lettres du mot-clé
   (en cas de lettre répétée, la colonne la plus à gauche passe d'abord) ;
3. on lit chaque colonne de haut en bas, dans cet ordre.

Exemple avec PORTE :      P O R T E      ordre de lecture : E, O, P, R, T
                          R E N D E
                          Z V O U S
                          A M I D I      -> ESI EVM RZA NOI DUD
"""

from .utils import normaliser

BOURRAGE = "X"


def ordre_colonnes(mot_cle: str) -> list[int]:
    """Indices des colonnes dans l'ordre de lecture (ordre alphabétique du mot-clé)."""
    return sorted(range(len(mot_cle)), key=lambda i: (mot_cle[i], i))


def _preparer_mot_cle(mot_cle: str) -> str:
    mot_cle = normaliser(mot_cle)
    if not mot_cle:
        raise ValueError("Le mot-clé doit contenir au moins une lettre.")
    return mot_cle


def chiffrer(message: str, mot_cle: str) -> str:
    message = normaliser(message)
    mot_cle = _preparer_mot_cle(mot_cle)
    n = len(mot_cle)

    reste = len(message) % n
    if reste:
        message += BOURRAGE * (n - reste)

    lignes = [message[i:i + n] for i in range(0, len(message), n)]
    return "".join("".join(ligne[col] for ligne in lignes)
                   for col in ordre_colonnes(mot_cle))


def dechiffrer(chiffre: str, mot_cle: str, retirer_bourrage: bool = False) -> str:
    """Remet les colonnes à leur place puis relit le tableau ligne par ligne.

    Si retirer_bourrage est vrai, les X ajoutés à la fin sont supprimés
    (attention : un vrai X final du message serait supprimé aussi).
    """
    chiffre = normaliser(chiffre)
    mot_cle = _preparer_mot_cle(mot_cle)
    n = len(mot_cle)

    if len(chiffre) % n:
        raise ValueError(f"La longueur du texte ({len(chiffre)}) n'est pas un multiple "
                         f"de la longueur du mot-clé ({n}).")

    nb_lignes = len(chiffre) // n
    colonnes = [""] * n
    for rang, col in enumerate(ordre_colonnes(mot_cle)):
        colonnes[col] = chiffre[rang * nb_lignes:(rang + 1) * nb_lignes]

    texte = "".join(colonnes[col][ligne]
                    for ligne in range(nb_lignes) for col in range(n))
    return texte.rstrip(BOURRAGE) if retirer_bourrage else texte
