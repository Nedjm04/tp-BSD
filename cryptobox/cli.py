"""Interface en ligne de commande de CryptoBox.

Sans argument, lance un menu interactif. Exemples en mode commande :

    python -m cryptobox cesar chiffrer -k 3 BONJOUR
    python -m cryptobox cesar bruteforce ERQMRXU
    python -m cryptobox substitution chiffrer -k QWERTYUIOPASDFGHJKLZXCVBNM ATTAQUE
    python -m cryptobox transposition chiffrer -k PORTE RENDEZVOUSAMIDI
    python -m cryptobox rsa cles -p 5 -q 11 -e 3
    python -m cryptobox rsa dechiffrer -n 8639 -d 6959 -f sujets/tp3-groupe39/flag_rsa.txt
    python -m cryptobox rsa casser -n 25159 -e 19 -f sujets/tp3-groupe39/casse_rsa.txt
    python -m cryptobox sha256 texte abc
    python -m cryptobox sha256 comparer a.txt b.txt
    python -m cryptobox sha256 motdepasse <EMPREINTE>
    python -m cryptobox couches resoudre --ordre cesar,substitution,transposition \\
        --cle-sub QWERTYUIOPASDFGHJKLZXCVBNM --mot-cle PORTE <MESSAGE>
"""

import argparse
import sys

from . import analyse, cesar, couches, empreintes, rsa, substitution, transposition, vigenere

# --------------------------------------------------------------------------- #
# Affichage
# --------------------------------------------------------------------------- #


def afficher_bruteforce(candidats, tout=True):
    """candidats : liste de (k, texte, score), déjà triée par score."""
    meilleur = candidats[0][0]
    lignes = sorted(candidats) if tout else candidats[:5]
    print(f"{'k':>3}  {'score':>9}  texte")
    for k, texte, sc in lignes:
        marque = "  <== le plus lisible" if k == meilleur else ""
        print(f"{k:>3}  {sc:>9.1f}  {texte}{marque}")
    k, texte, _ = candidats[0]
    print(f"\nClé César la plus probable : k = {k}")
    print(f"Texte : {texte}")
    mots = analyse.mots_trouves(texte)
    if mots:
        print(f"Mots reconnus : {', '.join(mots)}")
    for flag in couches.chercher_flag(texte):
        print(f"Flag possible : {flag}")


def _apercu(texte, n=70):
    texte = " ".join(texte.split())
    return texte if len(texte) <= n else texte[:n] + "..."


def afficher_casse_vigenere(texte, longueur, methode="frequence", complet=False):
    """Affiche le calcul colonne par colonne, la clé et le texte déchiffré."""
    nb = len(vigenere.colonnes(texte, 1)[0])
    print(f"Lettres analysées : {nb}   Longueur de clé : {longueur}   Méthode : {methode}\n")
    if methode == "frequence":
        print(f"{'colonne':>7}  {'lettres':>7}  {'+ fréquente':>11}  {'décalage':>8}  clé")
        for d in vigenere.detail_colonnes(texte, longueur):
            print(f"{d['colonne']:>7}  {d['nb_lettres']:>7}  "
                  f"{d['plus_frequente'] + ' (' + str(d['occurrences']) + ')':>11}  "
                  f"{d['plus_frequente']}-E = {d['decalage']:>2}  {d['lettre_cle']}")
    cle, clair = vigenere.casser(texte, longueur, methode)
    print(f"\nClé trouvée : {cle}   (flag : BSD{{{cle}}})\n")
    print(clair.strip() if complet else _apercu(clair, 300))


def afficher_longueurs(texte, l_min, l_max, methode="frequence"):
    choisi, resultats = vigenere.trouver_longueur(texte, l_min, l_max, methode)
    print(f"{'L':>3}  {'IC moyen':>8}  {'clé':<12}  début du texte déchiffré")
    for r in resultats:
        marque = "  <== plus petite longueur lisible" if r is choisi else ""
        print(f"{r['longueur']:>3}  {r['ic']:>8.4f}  {r['cle']:<12}  "
              f"{_apercu(r['debut'], 38)}{marque}")
    print(f"\n(IC ≈ {vigenere.IC_FRANCAIS} pour du français, ≈ {vigenere.IC_ALEATOIRE:.4f} "
          f"pour du hasard ; seuil retenu : {vigenere.SEUIL_IC})")
    print(f"\nLongueur trouvée : {choisi['longueur']}   Clé : {choisi['cle']}   "
          f"(flag : BSD{{{choisi['cle']}}})\n")
    print(_apercu(vigenere.dechiffrer(texte, choisi["cle"]), 300))


# --------------------------------------------------------------------------- #
# Mode commande
# --------------------------------------------------------------------------- #


def _texte(args):
    if args.fichier:
        with open(args.fichier, encoding="utf-8") as f:
            return f.read()
    if args.texte:
        return " ".join(args.texte)
    raise SystemExit("Erreur : donnez un texte ou --fichier.")


def _ajouter_texte(p):
    p.add_argument("texte", nargs="*", help="texte à traiter (normalisé en A-Z)")
    p.add_argument("-f", "--fichier", help="lire le texte dans un fichier")


def construire_parser():
    parser = argparse.ArgumentParser(
        prog="cryptobox",
        description="CryptoBox : César, substitution, transposition, Vigenère, RSA jouet, SHA-256.")
    sous = parser.add_subparsers(dest="commande")

    # César
    p = sous.add_parser("cesar", help="chiffre de César")
    p.add_argument("action", choices=["chiffrer", "dechiffrer", "bruteforce"])
    p.add_argument("-k", "--cle", type=int, help="décalage (obligatoire sauf bruteforce)")
    _ajouter_texte(p)

    # Substitution
    p = sous.add_parser("substitution", help="substitution mono-alphabétique")
    p.add_argument("action", choices=["chiffrer", "dechiffrer"])
    p.add_argument("-k", "--cle", required=True, help="alphabet de 26 lettres")
    _ajouter_texte(p)

    # Transposition
    p = sous.add_parser("transposition", help="transposition par colonnes")
    p.add_argument("action", choices=["chiffrer", "dechiffrer"])
    p.add_argument("-k", "--cle", required=True, help="mot-clé")
    p.add_argument("--sans-bourrage", action="store_true",
                   help="retirer les X de fin après déchiffrement")
    _ajouter_texte(p)

    # Multi-couches
    p = sous.add_parser("couches", help="message à plusieurs couches (challenge)")
    p.add_argument("action", choices=["chiffrer", "dechiffrer", "resoudre"])
    p.add_argument("--ordre", required=True,
                   help="ordre du CHIFFREMENT, ex. cesar,substitution,transposition ou CST")
    p.add_argument("-k", "--cle-cesar", type=int, help="clé César (inutile pour resoudre)")
    p.add_argument("--cle-sub", help="clé de substitution (26 lettres)")
    p.add_argument("--mot-cle", help="mot-clé de transposition")
    p.add_argument("--top", action="store_true", help="resoudre : n'afficher que les 5 meilleurs")
    _ajouter_texte(p)

    # Vigenère
    p = sous.add_parser("vigenere", help="chiffre de Vigenère et casseur")
    p.add_argument("action", choices=["chiffrer", "dechiffrer", "casser"])
    p.add_argument("-k", "--cle", help="clé (chiffrer / dechiffrer)")
    p.add_argument("-L", "--longueur", type=int,
                   help="casser : longueur de la clé (si absente, essai de --min à --max)")
    p.add_argument("--min", type=int, default=2, help="casser : longueur minimale essayée (2)")
    p.add_argument("--max", type=int, default=10, help="casser : longueur maximale essayée (10)")
    p.add_argument("--methode", choices=["frequence", "chi2"], default="frequence",
                   help="casser : lettre la plus fréquente = E (défaut) ou test du chi-deux")
    p.add_argument("--complet", action="store_true", help="casser : afficher tout le texte déchiffré")
    _ajouter_texte(p)

    # RSA jouet (TP 3, partie A)
    p = sous.add_parser("rsa", help="RSA jouet codé à la main")
    p.add_argument("action", choices=["cles", "chiffrer", "dechiffrer", "casser"])
    p.add_argument("-p", type=int, help="cles / chiffrer : nombre premier p")
    p.add_argument("-q", type=int, help="cles / chiffrer : nombre premier q")
    p.add_argument("-e", type=int, help="exposant public e")
    p.add_argument("-n", type=int, help="module n")
    p.add_argument("-d", type=int, help="dechiffrer : exposant privé d")
    p.add_argument("--nombres", action="store_true",
                   help="chiffrer : le texte est une suite de nombres et non un mot")
    _ajouter_texte(p)

    # SHA-256 (TP 3, partie B)
    p = sous.add_parser("sha256", help="empreintes SHA-256 (hashlib)")
    p.add_argument("action", choices=["texte", "fichier", "comparer", "motdepasse"])
    p.add_argument("valeurs", nargs="*",
                   help="texte, chemin(s) de fichier(s) ou empreinte selon l'action")
    p.add_argument("-L", "--longueur", type=int, default=4,
                   help="motdepasse : nombre de lettres majuscules (4)")

    sous.add_parser("menu", help="menu interactif")
    return parser


def executer(args):
    if args.commande in (None, "menu"):
        return menu()

    if args.commande == "sha256":
        return executer_sha256(args)
    if args.commande == "rsa":
        return executer_rsa(args, _texte(args) if (args.texte or args.fichier) else "")

    texte = _texte(args)

    if args.commande == "cesar":
        if args.action == "bruteforce":
            candidats = sorted(((k, t, analyse.score(t)) for k, t in cesar.force_brute(texte)),
                               key=lambda c: c[2])
            afficher_bruteforce(candidats)
            return 0
        if args.cle is None:
            raise SystemExit("Erreur : la clé -k est obligatoire.")
        fn = cesar.chiffrer if args.action == "chiffrer" else cesar.dechiffrer
        print(fn(texte, args.cle))

    elif args.commande == "substitution":
        fn = substitution.chiffrer if args.action == "chiffrer" else substitution.dechiffrer
        print(fn(texte, args.cle))

    elif args.commande == "transposition":
        if args.action == "chiffrer":
            print(transposition.chiffrer(texte, args.cle))
        else:
            print(transposition.dechiffrer(texte, args.cle, args.sans_bourrage))

    elif args.commande == "couches":
        if args.action == "resoudre":
            candidats = couches.resoudre(texte, args.ordre, args.cle_sub, args.mot_cle)
            print("Couches à retirer, dans l'ordre :",
                  " -> ".join(reversed(couches.lire_ordre(args.ordre))), "\n")
            afficher_bruteforce(candidats, tout=not args.top)
            return 0
        if args.cle_cesar is None and "cesar" in couches.lire_ordre(args.ordre):
            raise SystemExit("Erreur : la clé César -k est obligatoire.")
        fn = couches.chiffrer_couches if args.action == "chiffrer" else couches.dechiffrer_couches
        print(fn(texte, args.ordre, args.cle_cesar, args.cle_sub, args.mot_cle))

    elif args.commande == "vigenere":
        if args.action == "casser":
            if args.longueur:
                afficher_casse_vigenere(texte, args.longueur, args.methode, args.complet)
            else:
                afficher_longueurs(texte, args.min, args.max, args.methode)
            return 0
        if not args.cle:
            raise SystemExit("Erreur : la clé -k est obligatoire.")
        fn = vigenere.chiffrer if args.action == "chiffrer" else vigenere.dechiffrer
        print(fn(texte, args.cle))
    return 0


def afficher_cles(cles):
    print(f"p = {cles['p']}   q = {cles['q']}")
    print(f"n = p × q = {cles['n']}")
    print(f"φ = (p − 1) × (q − 1) = {cles['phi']}")
    print(f"e = {cles['e']}   (valide : aucun diviseur commun avec φ)")
    print(f"d = {cles['d']}   (e × d mod φ = {cles['e'] * cles['d'] % cles['phi']})")
    print(f"Clé publique (n, e) = ({cles['n']}, {cles['e']})   "
          f"Clé privée (n, d) = ({cles['n']}, {cles['d']})")


def afficher_dechiffrement_rsa(nombres, d, n):
    print(f"{'chiffré':>8}  {'clair':>5}  lettre")
    for c in nombres:
        m = rsa.dechiffrer(c, d, n)
        print(f"{c:>8}  {m:>5}  {rsa.lettre(m) if m <= 25 else '?'}")
    mot = rsa.dechiffrer_mot(nombres, d, n)
    print(f"\nMot déchiffré : {mot}   (flag : BSD{{{mot}}})")


def _cle_n_e(args):
    if args.n is None and args.p and args.q:
        args.n = args.p * args.q
    if args.n is None or args.e is None:
        raise SystemExit("Erreur : il faut -n et -e (ou -p, -q et -e).")


def executer_rsa(args, texte):
    if args.action == "cles":
        if None in (args.p, args.q, args.e):
            raise SystemExit("Erreur : il faut -p, -q et -e.")
        afficher_cles(rsa.fabriquer_cles(args.p, args.q, args.e))
    elif args.action == "chiffrer":
        _cle_n_e(args)
        if args.nombres:
            print(" ".join(str(rsa.chiffrer(m, args.e, args.n)) for m in rsa.lire_nombres(texte)))
        else:
            print(" ".join(map(str, rsa.chiffrer_mot(texte, args.e, args.n))))
    elif args.action == "dechiffrer":
        if args.n is None or args.d is None:
            raise SystemExit("Erreur : il faut -n et -d.")
        afficher_dechiffrement_rsa(rsa.lire_nombres(texte), args.d, args.n)
    elif args.action == "casser":
        _cle_n_e(args)
        cles = rsa.casser(args.n, args.e)
        print(f"Diviseurs essayés à partir de 2 : premier diviseur de n trouvé = {cles['p']}\n")
        afficher_cles(cles)
        if texte:
            print()
            afficher_dechiffrement_rsa(rsa.lire_nombres(texte), cles["d"], cles["n"])
    return 0


def executer_sha256(args):
    v = args.valeurs
    if args.action == "texte":
        texte = " ".join(v)
        print(f"SHA-256({texte!r}) = {empreintes.sha256_texte(texte)}")
    elif args.action == "fichier":
        if not v:
            raise SystemExit("Erreur : donnez au moins un fichier.")
        for chemin in v:
            print(f"{empreintes.sha256_fichier(chemin)}  {chemin}")
    elif args.action == "comparer":
        if len(v) != 2:
            raise SystemExit("Erreur : donnez exactement deux fichiers.")
        identiques, h1, h2 = empreintes.comparer_fichiers(v[0], v[1])
        print(f"{h1}  {v[0]}\n{h2}  {v[1]}")
        print("\nRésultat : fichiers IDENTIQUES" if identiques
              else "\nRésultat : fichiers DIFFÉRENTS (au moins un a été modifié)")
        return 0 if identiques else 2
    elif args.action == "motdepasse":
        if len(v) != 1:
            raise SystemExit("Erreur : donnez l'empreinte (ou un fichier qui la contient).")
        empreinte = v[0]
        try:
            with open(empreinte, encoding="utf-8") as f:
                empreinte = f.read()
        except OSError:
            pass
        mot, essais = empreintes.retrouver_mot_de_passe(empreinte, args.longueur)
        if mot is None:
            print(f"Aucun mot de {args.longueur} lettres trouvé ({essais} essais).")
            return 1
        print(f"Mot de passe trouvé : {mot}   après {essais} essais   (flag : BSD{{{mot}}})")
    return 0


# --------------------------------------------------------------------------- #
# Menu interactif
# --------------------------------------------------------------------------- #

MENU = """
=============== CryptoBox · briques 1 à 3 ==========
 1. César : chiffrer
 2. César : déchiffrer
 3. César : force brute (25 clés)
 4. Substitution : chiffrer
 5. Substitution : déchiffrer
 6. Transposition : chiffrer
 7. Transposition : déchiffrer
 8. Message à trois couches : résoudre le challenge
 9. Message à trois couches : chiffrer (pour tester)
10. Vigenère : chiffrer
11. Vigenère : déchiffrer
12. Vigenère : casser (longueur de clé connue)
13. Vigenère : casser (longueur inconnue, essai de 2 à 10)
14. RSA : fabriquer les clés (p, q, e)
15. RSA : chiffrer un mot
16. RSA : déchiffrer (clé privée n, d)
17. RSA : casser (clé publique n, e seulement)
18. SHA-256 : empreinte d'un texte
19. SHA-256 : empreinte d'un fichier
20. SHA-256 : comparer deux fichiers
21. SHA-256 : retrouver un mot de passe de 4 lettres
 0. Quitter
=====================================================
(pour les choix 12 et 13, donnez le chemin d'un fichier texte)"""


def _demander(question):
    return input(f"{question} : ").strip()


def _demander_entier(question):
    while True:
        try:
            return int(_demander(question))
        except ValueError:
            print("Entrez un nombre entier.")


def _lire_texte_ou_fichier():
    """Un long texte se colle mal dans un terminal : on accepte un chemin de fichier."""
    reponse = _demander("Chemin du fichier (ou texte chiffré)")
    try:
        with open(reponse, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return reponse


def menu():
    while True:
        print(MENU)
        choix = _demander("Votre choix")
        try:
            if choix == "0":
                return 0
            if choix in ("1", "2"):
                t, k = _demander("Texte"), _demander_entier("Clé k")
                fn = cesar.chiffrer if choix == "1" else cesar.dechiffrer
                print("\nRésultat :", fn(t, k))
            elif choix == "3":
                t = _demander("Texte chiffré")
                cand = sorted(((k, x, analyse.score(x)) for k, x in cesar.force_brute(t)),
                              key=lambda c: c[2])
                print()
                afficher_bruteforce(cand)
            elif choix in ("4", "5"):
                t, cle = _demander("Texte"), _demander("Clé (26 lettres)")
                fn = substitution.chiffrer if choix == "4" else substitution.dechiffrer
                print("\nRésultat :", fn(t, cle))
            elif choix in ("6", "7"):
                t, mc = _demander("Texte"), _demander("Mot-clé")
                fn = transposition.chiffrer if choix == "6" else transposition.dechiffrer
                print("\nRésultat :", fn(t, mc))
            elif choix == "8":
                t = _demander("Message chiffré")
                ordre = _demander("Ordre du chiffrement (ex. cesar,substitution,transposition)")
                cle = _demander("Clé de substitution")
                mc = _demander("Mot-clé de transposition")
                print()
                afficher_bruteforce(couches.resoudre(t, ordre, cle, mc))
            elif choix == "9":
                t = _demander("Message clair")
                ordre = _demander("Ordre du chiffrement (ex. cesar,substitution,transposition)")
                k = _demander_entier("Clé César")
                cle = _demander("Clé de substitution")
                mc = _demander("Mot-clé de transposition")
                print("\nRésultat :", couches.chiffrer_couches(t, ordre, k, cle, mc))
            elif choix in ("10", "11"):
                t, cle = _demander("Texte"), _demander("Clé")
                fn = vigenere.chiffrer if choix == "10" else vigenere.dechiffrer
                print("\nRésultat :", fn(t, cle))
            elif choix in ("12", "13"):
                t = _lire_texte_ou_fichier()
                print()
                if choix == "12":
                    afficher_casse_vigenere(t, _demander_entier("Longueur de la clé"))
                else:
                    afficher_longueurs(t, 2, 10)
            elif choix == "14":
                print()
                afficher_cles(rsa.fabriquer_cles(_demander_entier("p"), _demander_entier("q"),
                                                 _demander_entier("e")))
            elif choix == "15":
                mot, n, e = _demander("Mot"), _demander_entier("n"), _demander_entier("e")
                print("\nRésultat :", " ".join(map(str, rsa.chiffrer_mot(mot, e, n))))
            elif choix == "16":
                n, d = _demander_entier("n"), _demander_entier("d")
                nombres = rsa.lire_nombres(_lire_texte_ou_fichier())
                print()
                afficher_dechiffrement_rsa(nombres, d, n)
            elif choix == "17":
                n, e = _demander_entier("n"), _demander_entier("e")
                nombres = rsa.lire_nombres(_lire_texte_ou_fichier())
                cles = rsa.casser(n, e)
                print()
                afficher_cles(cles)
                print()
                afficher_dechiffrement_rsa(nombres, cles["d"], n)
            elif choix == "18":
                print("\nSHA-256 :", empreintes.sha256_texte(input("Texte : ")))
            elif choix == "19":
                print("\nSHA-256 :", empreintes.sha256_fichier(_demander("Chemin du fichier")))
            elif choix == "20":
                ok, h1, h2 = empreintes.comparer_fichiers(_demander("Fichier 1"),
                                                          _demander("Fichier 2"))
                print(f"\n{h1}\n{h2}\n" + ("IDENTIQUES" if ok else "DIFFÉRENTS (modifié)"))
            elif choix == "21":
                mot, essais = empreintes.retrouver_mot_de_passe(_demander("Empreinte SHA-256"))
                print(f"\nMot de passe : {mot}   ({essais} essais)")
            else:
                print("Choix invalide.")
        except (ValueError, OSError) as e:
            print(f"\nErreur : {e}")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0


def main(argv=None):
    args = construire_parser().parse_args(argv)
    try:
        return executer(args)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
