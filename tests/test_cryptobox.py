"""Tests de CryptoBox. Lancer avec : python -m unittest discover -s tests -v"""

import itertools
import random
import unittest
from pathlib import Path

import tempfile

from cryptobox import (cesar, couches, empreintes, normaliser, rsa, substitution,
                       transposition, vigenere)
from cryptobox.utils import ALPHABET, majuscules

CLE_SUB = "QWERTYUIOPASDFGHJKLZXCVBNM"
MESSAGE_FR = normaliser(
    "Bravo, vous avez retiré les trois couches du message. "
    "Votre outil fonctionne et le flag est BSDABCDEFGH")


class TestNormalisation(unittest.TestCase):
    def test_accents_espaces_ponctuation(self):
        self.assertEqual(normaliser("Élève, ça va ? Œuf 42"), "ELEVECAVAOEUF")


class TestCesar(unittest.TestCase):
    def test_exemple_sujet(self):
        self.assertEqual(cesar.chiffrer("BONJOUR", 3), "ERQMRXU")
        self.assertEqual(cesar.dechiffrer("ERQMRXU", 3), "BONJOUR")

    def test_aller_retour(self):
        for k in range(-30, 60):
            self.assertEqual(cesar.dechiffrer(cesar.chiffrer(ALPHABET, k), k), ALPHABET)

    def test_force_brute_25_cles(self):
        resultats = cesar.force_brute("ERQMRXU")
        self.assertEqual([k for k, _ in resultats], list(range(1, 26)))
        self.assertIn((3, "BONJOUR"), resultats)


class TestSubstitution(unittest.TestCase):
    def test_exemple_sujet(self):
        self.assertEqual(substitution.chiffrer("ATTAQUE", CLE_SUB), "QZZQJXT")
        self.assertEqual(substitution.dechiffrer("QZZQJXT", CLE_SUB), "ATTAQUE")

    def test_cle_invalide(self):
        with self.assertRaises(ValueError):
            substitution.chiffrer("ABC", "ABC")
        with self.assertRaises(ValueError):
            substitution.chiffrer("ABC", "A" * 26)

    def test_aller_retour_cle_aleatoire(self):
        rng = random.Random(1)
        for _ in range(50):
            cle = "".join(rng.sample(ALPHABET, 26))
            self.assertEqual(substitution.dechiffrer(substitution.chiffrer(MESSAGE_FR, cle), cle),
                             MESSAGE_FR)


class TestTransposition(unittest.TestCase):
    def test_exemple_sujet(self):
        self.assertEqual(transposition.chiffrer("RENDEZVOUSAMIDI", "PORTE"), "ESIEVMRZANOIDUD")
        self.assertEqual(transposition.dechiffrer("ESIEVMRZANOIDUD", "PORTE"), "RENDEZVOUSAMIDI")

    def test_bourrage(self):
        c = transposition.chiffrer("BONJOUR", "PORTE")  # 7 lettres -> 10 avec XXX
        self.assertEqual(len(c), 10)
        self.assertEqual(transposition.dechiffrer(c, "PORTE"), "BONJOURXXX")
        self.assertEqual(transposition.dechiffrer(c, "PORTE", retirer_bourrage=True), "BONJOUR")

    def test_lettres_repetees_dans_le_mot_cle(self):
        for mot in ["ALLO", "BANANE", "AAAA", "ZZA"]:
            c = transposition.chiffrer(MESSAGE_FR, mot)
            self.assertTrue(transposition.dechiffrer(c, mot).startswith(MESSAGE_FR))

    def test_longueur_invalide(self):
        with self.assertRaises(ValueError):
            transposition.dechiffrer("ABCDEFG", "PORTE")


class TestCouches(unittest.TestCase):
    def test_six_ordres_et_force_brute(self):
        """Pour chacun des 6 ordres possibles, on chiffre puis on retrouve k et le flag."""
        for ordre in itertools.permutations(["cesar", "substitution", "transposition"]):
            for k in (1, 7, 13, 25):
                with self.subTest(ordre=ordre, k=k):
                    c = couches.chiffrer_couches(MESSAGE_FR, ordre, k, CLE_SUB, "PORTE")
                    self.assertEqual(
                        couches.dechiffrer_couches(c, ordre, k, CLE_SUB, "PORTE")[:len(MESSAGE_FR)],
                        MESSAGE_FR)
                    meilleur_k, texte, _ = couches.resoudre(c, ordre, CLE_SUB, "PORTE")[0]
                    self.assertEqual(meilleur_k, k)
                    self.assertIn("BSD{ABCDEFGH}", couches.chercher_flag(texte))

    def test_challenge_binome_39(self):
        """Message court (10 lettres) : c'est le bourrage qui désigne la bonne clé."""
        ordre = "substitution,transposition,cesar"
        cle = "RXFKPLANTSUVDBZEGQWCYOIMHJ"
        k, texte, _ = couches.resoudre("VLRNDLFFJN", ordre, cle, "CHIEN")[0]
        self.assertEqual(k, 16)
        self.assertEqual(texte[:8], "CHENILLE")
        self.assertEqual(couches.chiffrer_couches("CHENILLE", ordre, 16, cle, "CHIEN"), "VLRNDLFFJN")

    def test_lecture_ordre(self):
        attendu = ["cesar", "substitution", "transposition"]
        for ecriture in ["cesar,substitution,transposition", "CST", "C S T", "césar > sub > trans"]:
            self.assertEqual(couches.lire_ordre(ecriture), attendu)


SUJET_TP2 = Path(__file__).resolve().parent.parent / "sujets" / "tp2-groupe39"


class TestVigenere(unittest.TestCase):
    def test_exemples_sujet(self):
        self.assertEqual(vigenere.chiffrer("ATTAQUE A L'AUBE", "CLE"), "CEXCBYG L P'CFFG")
        self.assertEqual(vigenere.chiffrer("LA CLE, 14H", "TP"), "EP VAX, 14W")
        self.assertEqual(vigenere.dechiffrer("CEXCBYG L P'CFFG", "CLE"), "ATTAQUE A L'AUBE")
        self.assertEqual(vigenere.dechiffrer("EP VAX, 14W", "TP"), "LA CLE, 14H")

    def test_conventions(self):
        # majuscules + accents retirés, le reste recopié tel quel
        self.assertEqual(vigenere.chiffrer("Clé à l'école", "A"), "CLE A L'ECOLE")
        # la clé n'avance pas sur les espaces, chiffres et ponctuation
        self.assertEqual(vigenere.chiffrer("A A", "AB"), "A B")
        self.assertEqual(vigenere.chiffrer("A, 1-A", "AB"), "A, 1-B")

    def test_aller_retour(self):
        rng = random.Random(2)
        texte = "Le TP n°2 : chiffrer, puis casser Vigenère !\nDeuxième ligne."
        for _ in range(50):
            cle = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(1, 12)))
            c = vigenere.chiffrer(texte, cle)
            self.assertEqual(vigenere.dechiffrer(c, cle), majuscules(texte))

    def test_colonnes(self):
        # seules les lettres comptent : lettres 1, 4 / 2, 5 / 3, 6
        self.assertEqual(vigenere.colonnes("AB CD, EF", 3), ["AD", "BE", "CF"])

    def test_sujet_groupe_39(self):
        flag = (SUJET_TP2 / "flag.txt").read_text(encoding="utf-8")
        casseur = (SUJET_TP2 / "casseur.txt").read_text(encoding="utf-8")
        bonus = (SUJET_TP2 / "bonus.txt").read_text(encoding="utf-8")
        self.assertEqual(vigenere.dechiffrer(flag, "YQZTFP").strip(), "SHABHNPW")
        for methode in ("frequence", "chi2"):
            self.assertEqual(vigenere.trouver_cle(casseur, 6, methode), "ADHEUO")
        choisi, _ = vigenere.trouver_longueur(bonus)
        self.assertEqual((choisi["longueur"], choisi["cle"]), (5, "FJCYG"))

    def test_casseur_sur_d_autres_cles(self):
        """Le casseur doit marcher sur n'importe quel texte français assez long."""
        clairs = [vigenere.dechiffrer((SUJET_TP2 / "casseur.txt").read_text(encoding="utf-8"), "ADHEUO"),
                  vigenere.dechiffrer((SUJET_TP2 / "bonus.txt").read_text(encoding="utf-8"), "FJCYG")]
        rng = random.Random(3)
        for clair in clairs:
            for L in range(2, 11):
                cle = "".join(rng.choice(ALPHABET) for _ in range(L))
                with self.subTest(cle=cle):
                    c = vigenere.chiffrer(clair, cle)
                    self.assertEqual(vigenere.trouver_cle(c, L), cle)
                    choisi, _ = vigenere.trouver_longueur(c)
                    self.assertEqual(choisi["cle"], cle)



class TestRSA(unittest.TestCase):
    def test_exemple_55(self):
        cles = rsa.fabriquer_cles(5, 11, 3)
        self.assertEqual((cles["n"], cles["phi"], cles["d"]), (55, 40, 27))
        self.assertEqual(rsa.chiffrer(9, 3, 55), 14)
        self.assertEqual(rsa.dechiffrer(14, 27, 55), 9)
        self.assertEqual(rsa.chiffrer_mot("BSD", 3, 55), [1, 2, 27])
        self.assertEqual(rsa.dechiffrer_mot([1, 2, 27], 27, 55), "BSD")

    def test_exemple_3233(self):
        cles = rsa.fabriquer_cles(61, 53, 17)
        self.assertEqual((cles["n"], cles["d"]), (3233, 2753))
        self.assertEqual(rsa.chiffrer(65, 17, 3233), 2790)
        self.assertEqual(rsa.dechiffrer(2790, 2753, 3233), 65)

    def test_puissance_mod_sans_pow(self):
        for m, e, n in [(2, 10, 1000), (7, 0, 13), (123, 45, 677), (0, 5, 9)]:
            self.assertEqual(rsa.puissance_mod(m, e, n), (m ** e) % n)

    def test_e_invalide(self):
        self.assertFalse(rsa.e_valide(4, 40))
        with self.assertRaises(ValueError):
            rsa.fabriquer_cles(5, 11, 5)

    def test_n_trop_petit(self):
        with self.assertRaises(ValueError):
            rsa.chiffrer_mot("A", 1, 15)

    def test_casser(self):
        self.assertEqual(rsa.factoriser(3233), (53, 61))
        cles = rsa.casser(3233, 17)
        self.assertEqual(cles["d"], 2753)
        chiffre = rsa.chiffrer_mot("CHIFFRER", 17, 3233)
        self.assertEqual(rsa.dechiffrer_mot(chiffre, cles["d"], 3233), "CHIFFRER")

    def test_aller_retour_alphabet(self):
        for p, q, e in [(5, 11, 3), (61, 53, 17), (139, 181, 19)]:
            cles = rsa.fabriquer_cles(p, q, e)
            c = rsa.chiffrer_mot(ALPHABET, e, cles["n"])
            self.assertEqual(rsa.dechiffrer_mot(c, cles["d"], cles["n"]), ALPHABET)


class TestSHA256(unittest.TestCase):
    def test_exemples_sujet(self):
        self.assertEqual(empreintes.sha256_texte("abc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertEqual(empreintes.sha256_texte(""),
                         "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        self.assertEqual(empreintes.sha256_texte("BSD"),
                         "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93")

    def test_fichiers(self):
        with tempfile.TemporaryDirectory() as dossier:
            a, b, c = (Path(dossier) / x for x in ("a.txt", "b.txt", "c.txt"))
            a.write_bytes(b"abc")
            b.write_bytes(b"abc")
            c.write_bytes(b"abd")
            self.assertEqual(empreintes.sha256_fichier(a), empreintes.sha256_texte("abc"))
            self.assertTrue(empreintes.comparer_fichiers(a, b)[0])
            self.assertFalse(empreintes.comparer_fichiers(a, c)[0])

    def test_mot_de_passe(self):
        cible = empreintes.sha256_texte("CAB")
        self.assertEqual(empreintes.retrouver_mot_de_passe(cible, 3)[0], "CAB")

if __name__ == "__main__":
    unittest.main()
