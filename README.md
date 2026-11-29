# CryptoBox · Brique 1

Boîte à outils de cryptographie classique, développée en binôme pour le TP 1 de BSD.
Le code est en Python 3 et n'utilise **aucune bibliothèque de cryptographie** (uniquement la bibliothèque standard : `argparse`, `unicodedata`, `re`).

## Fonctionnalités

| Chiffrement | Chiffrer | Déchiffrer | Attaque |
|---|---|---|---|
| César `C = (M + k) mod 26` | ✓ | ✓ | force brute sur les 25 clés, classement automatique |
| Substitution (clé de 26 lettres) | ✓ | ✓ | |
| Transposition par colonnes (mot-clé, bourrage X) | ✓ | ✓ | |
| Message à plusieurs couches, dans n'importe quel ordre | ✓ | ✓ | force brute de la clé César à travers toutes les couches |

Tous les textes sont ramenés à la convention du TP : majuscules A à Z, sans espaces, sans accents ni ponctuation (`"Élève, ça va ?"` devient `ELEVECAVA`).

## Installation

Il suffit de Python 3.9 ou plus récent, sans dépendance à installer.

```bash
git clone <url-du-depot>
cd cryptobox
```

## Utilisation

### Menu interactif

```bash
python -m cryptobox
```

### En ligne de commande

```bash
# César
python -m cryptobox cesar chiffrer -k 3 BONJOUR          # ERQMRXU
python -m cryptobox cesar dechiffrer -k 3 ERQMRXU        # BONJOUR
python -m cryptobox cesar bruteforce ERQMRXU             # 25 essais, le plus lisible est signalé

# Substitution
python -m cryptobox substitution chiffrer -k QWERTYUIOPASDFGHJKLZXCVBNM ATTAQUE    # QZZQJXT
python -m cryptobox substitution dechiffrer -k QWERTYUIOPASDFGHJKLZXCVBNM QZZQJXT  # ATTAQUE

# Transposition
python -m cryptobox transposition chiffrer -k PORTE RENDEZVOUSAMIDI      # ESIEVMRZANOIDUD
python -m cryptobox transposition dechiffrer -k PORTE ESIEVMRZANOIDUD    # RENDEZVOUSAMIDI
#   option --sans-bourrage pour retirer les X ajoutés en fin de message

# Message à trois couches : --ordre est l'ordre du CHIFFREMENT
python -m cryptobox couches resoudre \
    --ordre cesar,substitution,transposition \
    --cle-sub QWERTYUIOPASDFGHJKLZXCVBNM \
    --mot-cle PORTE \
    MESSAGECHIFFRE
```

L'ordre peut s'écrire `cesar,substitution,transposition`, `C S T` ou `CST`. Un texte long peut être lu dans un fichier avec `-f message.txt`.

## Résolution du challenge

Le message est chiffré par trois couches : César (clé `k` inconnue), substitution et transposition (clés connues).

1. On indique à l'outil l'ordre **du chiffrement** donné dans le sujet.
2. L'outil retire les couches dans l'ordre inverse (la dernière couche appliquée est retirée en premier).
3. Comme `k` est inconnue, il refait le déchiffrement complet pour chacune des 25 clés possibles, même quand César n'est pas la dernière couche à retirer.
4. Chaque candidat reçoit un score de lisibilité : un test du χ² entre ses fréquences de lettres et celles du français, plus un bonus pour les mots courants (`LES`, `EST`, `FLAG`, `BSD`…). Le meilleur candidat est signalé, mais les 25 restent affichés pour qu'on vérifie à l'œil.
5. Le flag est repéré automatiquement (`BSD` suivi de 8 lettres) et remis au format `BSD{XXXXXXXX}`.

### Notre challenge

- Ordre du chiffrement : *à compléter*
- Commande utilisée : *à compléter*
- Clé César retrouvée : *à compléter*
- Flag : *à compléter*

## Structure du projet

```
cryptobox/
├── cryptobox/
│   ├── utils.py          # alphabet, normalisation du texte
│   ├── cesar.py          # César + force brute
│   ├── substitution.py   # substitution mono-alphabétique
│   ├── transposition.py  # transposition par colonnes
│   ├── analyse.py        # score de lisibilité (fréquences du français)
│   ├── couches.py        # multi-couches, résolution du challenge, détection du flag
│   └── cli.py            # ligne de commande et menu interactif
└── tests/
    └── test_cryptobox.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```

Les tests couvrent les trois exemples du sujet, des allers-retours avec des clés aléatoires, le bourrage, les mots-clés à lettres répétées, et les 6 ordres de couches possibles (chiffrement, puis vérification que la force brute retrouve la bonne clé César et le flag).

## Choix de conception

- **Lettres répétées dans le mot-clé de transposition** : à lettre égale, la colonne la plus à gauche est lue en premier (cas non précisé par le sujet).
- **Bourrage** : les X de bourrage sont conservés par défaut au déchiffrement, car on ne peut pas distinguer un X de bourrage d'un vrai X. L'option `--sans-bourrage` les retire.
- **Code modulaire** : chaque chiffrement est dans son propre module, pour pouvoir ajouter les briques des séances suivantes sans toucher à l'existant.

## Auteurs

- *Nom Prénom 1*
- *Nom Prénom 2*
