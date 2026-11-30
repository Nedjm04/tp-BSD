"""Chiffre de Vigenère et casseur (brique 2 de CryptoBox).

Conventions du TP 2 :
- tout est mis en majuscules et les accents sont retirés ;
- espaces, chiffres et ponctuation sont recopiés tels quels ;
- la clé n'avance que sur les lettres : un espace, une virgule ou un
  chiffre ne consomme pas de lettre de clé.

Chiffrement : C_i = (M_i + K_j) mod 26, où j est le rang de la lettre
parmi les LETTRES du message (et non parmi tous les caractères), modulo
la longueur de la clé.
"""

from . import analyse
from .utils import ALPHABET, indice, lettre, majuscules, normaliser

# --------------------------------------------------------------------------- #
# Partie A : chiffrer / déchiffrer
# --------------------------------------------------------------------------- #


def _preparer_cle(cle: str) -> str:
    cle = normaliser(cle)
    if not cle:
        raise ValueError("La clé doit contenir au moins une lettre.")
    return cle


def _decaler(texte: str, cle: str, signe: int) -> str:
    cle = _preparer_cle(cle)
    sortie = []
    j = 0  # position dans la clé : n'avance que sur les lettres
    for c in majuscules(texte):
        if c in ALPHABET:
            decalage = indice(cle[j % len(cle)])
            sortie.append(lettre(indice(c) + signe * decalage))
            j += 1
        else:
            sortie.append(c)  # espace, chiffre, ponctuation : recopié tel quel
    return "".join(sortie)


def chiffrer(message: str, cle: str) -> str:
    """Exemple : chiffrer("ATTAQUE A L'AUBE", "CLE") -> "CEXCBYG L P'CFFG"."""
    return _decaler(message, cle, +1)


def dechiffrer(chiffre: str, cle: str) -> str:
    """Opération inverse : M_i = (C_i - K_j) mod 26."""
    return _decaler(chiffre, cle, -1)


# --------------------------------------------------------------------------- #
# Partie B : casseur
# --------------------------------------------------------------------------- #

IC_FRANCAIS = 0.0778   # indice de coïncidence d'un texte français
IC_ALEATOIRE = 1 / 26  # ≈ 0.0385 pour des lettres tirées au hasard
SEUIL_IC = 0.065       # au-dessus : la colonne « ressemble » à du français


def colonnes(texte: str, longueur: int) -> list[str]:
    """Découpe les lettres du texte en L colonnes.

    Colonne 1 : lettres 1, 1+L, 1+2L... ; colonne 2 : lettres 2, 2+L... ; etc.
    Toutes les lettres d'une même colonne ont été chiffrées avec la même
    lettre de clé : chaque colonne est donc un simple César.
    """
    lettres = normaliser(texte)
    return [lettres[i::longueur] for i in range(longueur)]


def frequences(texte: str) -> dict[str, int]:
    return {c: texte.count(c) for c in ALPHABET}


def lettre_plus_frequente(colonne: str) -> str:
    """En cas d'égalité, la première dans l'ordre alphabétique."""
    freq = frequences(colonne)
    return max(ALPHABET, key=lambda c: (freq[c], -indice(c)))


def decalage_par_frequence(colonne: str) -> int:
    """Méthode du TP : la lettre la plus fréquente est un E chiffré.

    décalage = (lettre la plus fréquente − E) mod 26
    """
    return (indice(lettre_plus_frequente(colonne)) - indice("E")) % 26


def decalage_par_chi2(colonne: str) -> int:
    """Variante plus robuste : on teste les 26 décalages et on garde celui
    dont les fréquences sont les plus proches de celles du français."""
    return min(range(26), key=lambda k: analyse.chi2(
        "".join(lettre(indice(c) - k) for c in colonne)))


METHODES = {"frequence": decalage_par_frequence, "chi2": decalage_par_chi2}


def trouver_cle(texte: str, longueur: int, methode: str = "frequence") -> str:
    """Retrouve la clé quand on connaît sa longueur L."""
    if longueur < 1:
        raise ValueError("La longueur de clé doit être au moins 1.")
    if methode not in METHODES:
        raise ValueError(f"Méthode inconnue : {methode} (frequence ou chi2).")
    return "".join(lettre(METHODES[methode](col)) for col in colonnes(texte, longueur))


def detail_colonnes(texte: str, longueur: int) -> list[dict]:
    """Le détail du calcul, colonne par colonne (pour l'affichage)."""
    details = []
    for i, col in enumerate(colonnes(texte, longueur), start=1):
        plus_freq = lettre_plus_frequente(col)
        d = decalage_par_frequence(col)
        details.append({
            "colonne": i,
            "nb_lettres": len(col),
            "plus_frequente": plus_freq,
            "occurrences": col.count(plus_freq),
            "decalage": d,
            "lettre_cle": lettre(d),
        })
    return details


def casser(texte: str, longueur: int, methode: str = "frequence") -> tuple[str, str]:
    """Renvoie (clé, texte déchiffré)."""
    cle = trouver_cle(texte, longueur, methode)
    return cle, dechiffrer(texte, cle)


# --------------------------------------------------------------------------- #
# Bonus : longueur inconnue
# --------------------------------------------------------------------------- #


def indice_coincidence(texte: str) -> float:
    """Probabilité que deux lettres prises au hasard dans le texte soient égales."""
    lettres = normaliser(texte)
    n = len(lettres)
    if n < 2:
        return 0.0
    return sum(k * (k - 1) for k in frequences(lettres).values()) / (n * (n - 1))


def ic_moyen(texte: str, longueur: int) -> float:
    """IC moyen des colonnes. Proche de 0,078 si L est la bonne longueur
    (ou un multiple), proche de 0,038 sinon."""
    cols = colonnes(texte, longueur)
    return sum(indice_coincidence(c) for c in cols) / longueur


def essayer_longueurs(texte: str, l_min: int = 2, l_max: int = 10,
                      methode: str = "frequence") -> list[dict]:
    """Essaie chaque longueur de l_min à l_max : clé trouvée, IC, lisibilité."""
    resultats = []
    for L in range(l_min, l_max + 1):
        cle, clair = casser(texte, L, methode)
        lettres = normaliser(clair)
        resultats.append({
            "longueur": L,
            "cle": cle,
            "ic": ic_moyen(texte, L),
            "chi2": analyse.chi2(lettres),
            "lisible": ic_moyen(texte, L) >= SEUIL_IC,
            "debut": clair,
        })
    return resultats


def trouver_longueur(texte: str, l_min: int = 2, l_max: int = 10,
                     methode: str = "frequence") -> tuple[dict, list[dict]]:
    """La bonne longueur est la PLUS PETITE qui donne un texte lisible
    (les multiples de la vraie longueur donnent aussi un texte lisible,
    avec une clé répétée : FJCYG -> FJCYGFJCYG)."""
    resultats = essayer_longueurs(texte, l_min, l_max, methode)
    lisibles = [r for r in resultats if r["lisible"]]
    choisi = lisibles[0] if lisibles else max(resultats, key=lambda r: r["ic"])
    return choisi, resultats
