"""RSA jouet, codé à la main (TP 3, partie A).

Aucune bibliothèque RSA et aucune puissance modulaire toute faite :
pas de pow(m, e, n). Tout suit les étapes du sujet, volontairement simples
(les nombres sont petits, c'est un RSA « jouet »).

Conventions pour les mots : A = 0, B = 1 ... Z = 25, chaque lettre est
chiffrée seule (un mot de 8 lettres donne 8 nombres), il faut n > 25.
"""

from .utils import indice, lettre, normaliser


def puissance_mod(m: int, e: int, n: int) -> int:
    """m^e mod n par multiplications répétées : r = 1, puis e fois r = (r × m) mod n."""
    if n <= 0:
        raise ValueError("n doit être strictement positif.")
    if e < 0:
        raise ValueError("l'exposant doit être positif.")
    r = 1 % n
    for _ in range(e):
        r = (r * m) % n
    return r


def e_valide(e: int, phi: int) -> bool:
    """Aucun nombre de 2 à e ne doit diviser à la fois e et φ (e et φ premiers entre eux)."""
    if e < 2 or e >= phi:
        return False
    for k in range(2, e + 1):
        if e % k == 0 and phi % k == 0:
            return False
    return True


def trouver_d(e: int, phi: int) -> int:
    """Essaie d = 1, 2, 3... jusqu'à ce que (e × d) mod φ = 1."""
    if not e_valide(e, phi):
        raise ValueError(f"e = {e} n'est pas valide : il partage un diviseur avec φ = {phi}.")
    d = 1
    while (e * d) % phi != 1:
        d += 1
    return d


def fabriquer_cles(p: int, q: int, e: int) -> dict:
    """À partir de p, q et e : n = p × q, φ = (p − 1)(q − 1), puis d."""
    n = p * q
    phi = (p - 1) * (q - 1)
    d = trouver_d(e, phi)
    return {"p": p, "q": q, "n": n, "phi": phi, "e": e, "d": d}


def chiffrer(m: int, e: int, n: int) -> int:
    """c = m^e mod n."""
    if not 0 <= m < n:
        raise ValueError(f"le message {m} doit être compris entre 0 et n − 1 = {n - 1}.")
    return puissance_mod(m, e, n)


def dechiffrer(c: int, d: int, n: int) -> int:
    """m = c^d mod n."""
    return puissance_mod(c, d, n)


# --------------------------------------------------------------------------- #
# Mots : une lettre = un nombre
# --------------------------------------------------------------------------- #


def _verifier_n(n: int):
    if n <= 25:
        raise ValueError(f"il faut n > 25 pour chiffrer des lettres (n = {n}).")


def chiffrer_mot(mot: str, e: int, n: int) -> list:
    """Chaque lettre (A = 0 ... Z = 25) est chiffrée seule."""
    _verifier_n(n)
    return [chiffrer(indice(c), e, n) for c in normaliser(mot)]


def dechiffrer_mot(nombres, d: int, n: int) -> str:
    """Déchiffre chaque nombre puis le reconvertit en lettre."""
    _verifier_n(n)
    resultat = []
    for c in nombres:
        m = dechiffrer(int(c), d, n)
        if m > 25:
            raise ValueError(f"{c} se déchiffre en {m}, qui n'est pas une lettre : mauvaise clé ?")
        resultat.append(lettre(m))
    return "".join(resultat)


# --------------------------------------------------------------------------- #
# Casser RSA : retrouver p et q à partir de n
# --------------------------------------------------------------------------- #


def factoriser(n: int) -> tuple:
    """Essaie les diviseurs 2, 3, 4... de n ; le premier trouvé donne p, et q = n / p."""
    k = 2
    while k * k <= n:
        if n % k == 0:
            return k, n // k
        k += 1
    raise ValueError(f"n = {n} est premier : impossible de trouver p et q.")


def casser(n: int, e: int) -> dict:
    """Clé publique seule : factorise n, calcule φ puis d."""
    p, q = factoriser(n)
    return fabriquer_cles(p, q, e)


def lire_nombres(texte: str) -> list:
    """« 5686 2733, 2235 » -> [5686, 2733, 2235]."""
    return [int(x) for x in texte.replace(",", " ").split()]
