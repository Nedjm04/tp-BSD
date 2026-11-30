"""Interface en ligne de commande de CryptoBox.

Sans argument, lance un menu interactif. Exemples en mode commande :

    python -m cryptobox cesar chiffrer -k 3 BONJOUR
    python -m cryptobox cesar bruteforce ERQMRXU
    python -m cryptobox substitution chiffrer -k QWERTYUIOPASDFGHJKLZXCVBNM ATTAQUE
    python -m cryptobox transposition chiffrer -k PORTE RENDEZVOUSAMIDI
    python -m cryptobox couches resoudre --ordre cesar,substitution,transposition \\
        --cle-sub QWERTYUIOPASDFGHJKLZXCVBNM --mot-cle PORTE <MESSAGE>
"""

import argparse
import sys

from . import analyse, cesar, couches, substitution, transposition, vigenere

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
        description="CryptoBox, brique 1 : César, substitution, transposition.")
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

    sous.add_parser("menu", help="menu interactif")
    return parser


def executer(args):
    if args.commande in (None, "menu"):
        return menu()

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


# --------------------------------------------------------------------------- #
# Menu interactif
# --------------------------------------------------------------------------- #

MENU = """
=============== CryptoBox · brique 1 ===============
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
            else:
                print("Choix invalide.")
        except ValueError as e:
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
