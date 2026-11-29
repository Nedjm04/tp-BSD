"""Tests de CryptoBox. Lancer avec : python -m unittest discover -s tests -v"""

import itertools
import random
import unittest

from cryptobox import cesar, couches, normaliser, substitution, transposition
from cryptobox.utils import ALPHABET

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

    def test_lecture_ordre(self):
        attendu = ["cesar", "substitution", "transposition"]
        for ecriture in ["cesar,substitution,transposition", "CST", "C S T", "césar > sub > trans"]:
            self.assertEqual(couches.lire_ordre(ecriture), attendu)


if __name__ == "__main__":
    unittest.main()
