# CryptoBox

Boîte à outils de cryptographie classique, développée en binôme (groupe 39) pour les TP de BSD et complétée à chaque séance.
Le code est en Python 3 et n'utilise **aucune bibliothèque de cryptographie** : uniquement la bibliothèque standard (`argparse`, `unicodedata`, `re`).

| Brique | Séance | Contenu |
|---|---|---|
| 1 | TP 1 | César (+ force brute), substitution, transposition par colonnes, message à trois couches |
| 2 | TP 2 | Vigenère (chiffrer, déchiffrer), casseur de Vigenère, recherche de la longueur de clé |

## Sommaire

1. [Installation et lancement](#1-installation-et-lancement)
2. [Brique 2 · Vigenère (TP 2)](#2-brique-2--vigenère-tp-2)
3. [Brique 1 · César, substitution, transposition (TP 1)](#3-brique-1--césar-substitution-transposition-tp-1)
4. [Structure du projet et tests](#4-structure-du-projet-et-tests)
5. [Réponses aux challenges](#5-réponses-aux-challenges)

---

## 1. Installation et lancement

Il faut Python 3.9 ou plus récent. Il n'y a aucune dépendance à installer.

```bash
git clone https://github.com/Nedjm04/tp-BSD.git
cd tp-BSD
```

**Menu interactif** : lancez simplement

```bash
python -m cryptobox
```

**Ligne de commande** : `python -m cryptobox <chiffrement> <action> [options] <texte>`.
Un long texte se lit dans un fichier avec `-f fichier.txt`. L'aide s'affiche avec `python -m cryptobox vigenere -h`.

```bash
# Vigenère
python -m cryptobox vigenere chiffrer   -k CLE "ATTAQUE A L'AUBE"        # CEXCBYG L P'CFFG
python -m cryptobox vigenere dechiffrer -k CLE "CEXCBYG L P'CFFG"        # ATTAQUE A L'AUBE
python -m cryptobox vigenere casser -L 6 -f texte.txt                    # longueur connue
python -m cryptobox vigenere casser -f texte.txt                         # longueur inconnue (2 à 10)
python -m cryptobox vigenere casser -L 6 -f texte.txt --complet          # tout le texte déchiffré
python -m cryptobox vigenere casser -L 6 -f texte.txt --methode chi2     # variante chi-deux

# César, substitution, transposition (TP 1)
python -m cryptobox cesar chiffrer -k 3 BONJOUR                          # ERQMRXU
python -m cryptobox cesar bruteforce ERQMRXU
python -m cryptobox substitution chiffrer -k QWERTYUIOPASDFGHJKLZXCVBNM ATTAQUE   # QZZQJXT
python -m cryptobox transposition chiffrer -k PORTE RENDEZVOUSAMIDI      # ESIEVMRZANOIDUD
python -m cryptobox couches resoudre --ordre substitution,transposition,cesar \
    --cle-sub RXFKPLANTSUVDBZEGQWCYOIMHJ --mot-cle CHIEN VLRNDLFFJN
```

---

## 2. Brique 2 · Vigenère (TP 2)

Code : [`cryptobox/vigenere.py`](cryptobox/vigenere.py)

### 2.1 Partie A · Chiffrer et déchiffrer

**Principe.** La clé est un mot. Chaque lettre du message est décalée comme dans César, mais d'un décalage qui change à chaque lettre : celui de la lettre de clé correspondante (A = 0, B = 1… Z = 25). Une fois au bout de la clé, on la reprend depuis le début.

```
Chiffrer   : C = (M + K) mod 26
Déchiffrer : M = (C − K) mod 26
```

**Conventions respectées.**

| Règle | Comment elle est codée |
|---|---|
| Tout en majuscules, accents retirés | `utils.majuscules()` décompose chaque caractère (Unicode NFD) et supprime les accents : `"Clé à l'école"` → `"CLE A L'ECOLE"` |
| Espaces, chiffres, ponctuation recopiés tels quels | dans la boucle, un caractère qui n'est pas dans `A-Z` est ajouté sans changement |
| La clé n'avance que sur les lettres | un compteur `j` sert d'indice dans la clé et n'est incrémenté **que** quand on chiffre une lettre |

```python
j = 0
for c in majuscules(texte):
    if c in ALPHABET:
        sortie.append(lettre(indice(c) + signe * indice(cle[j % len(cle)])))
        j += 1                    # la clé n'avance que sur une lettre
    else:
        sortie.append(c)          # espace, chiffre, ponctuation : recopié
```

Chiffrer et déchiffrer partagent la même fonction : seul le signe change (`+1` ou `−1`).

**Exemple détaillé.** `ATTAQUE A L'AUBE` avec la clé `CLE` :

```
Message : A T T A Q U E   A   L ' A U B E
Clé     : C L E C L E C   L   E   C L E C      (l'espace et l'apostrophe ne consomment rien)
Chiffré : C E X C B Y G   L   P ' C F F G
```

![Partie A](docs/captures/1-vigenere.png)

### 2.2 Partie B · Casseur (longueur de clé connue)

**Idée.** Si la clé fait L lettres, alors les lettres 1, 1+L, 1+2L… ont toutes été chiffrées avec la **même** lettre de clé. Chacune de ces colonnes est donc un simple chiffre de César, qu'on casse par analyse de fréquences : en français, la lettre la plus fréquente est presque toujours le E.

**Algorithme** (`trouver_cle`) :

1. **Garder seulement les lettres** du texte chiffré (`normaliser`) : retours à la ligne, espaces et ponctuation ne comptent pas.
2. **Découper en L colonnes** (`colonnes`) : `lettres[i::L]` pour `i` de 0 à L−1. En Python, cette tranche donne exactement les lettres i, i+L, i+2L…
3. **Trouver la lettre la plus fréquente** de chaque colonne (`lettre_plus_frequente`). C'est un E chiffré. En cas d'égalité, on prend la première dans l'ordre alphabétique.
4. **Calculer le décalage** : `(lettre − E) mod 26`. Le `mod 26` ajoute 26 si le résultat est négatif. La lettre de clé est la lettre de ce rang (`A = 0`, `B = 1`…).
5. **Assembler** les L lettres : c'est la clé. On **vérifie** en déchiffrant avec le module de la partie A.

Le casseur affiche le détail du calcul pour chaque colonne :

![Partie B](docs/captures/2-casseur.png)

**Variante χ² (`--methode chi2`).** La règle « lettre la plus fréquente = E » peut échouer sur une colonne trop courte, quand un A ou un S dépasse le E par hasard. La variante teste alors les 26 décalages possibles de la colonne et garde celui dont les fréquences sont les plus proches de celles du français (test du chi-deux). Sur nos textes, les deux méthodes donnent la même clé.

### 2.3 Bonus · Longueur de clé inconnue

**Idée.** On essaie toutes les longueurs de L = 2 à 10. Pour chacune, on casse le texte comme en 2.2. Seule la bonne longueur donne un texte lisible. Ses **multiples** donnent aussi un texte lisible (L = 10 donne la clé répétée deux fois), donc on garde la **plus petite** longueur lisible.

**Comment l'outil décide qu'un texte est lisible.** Il calcule l'**indice de coïncidence (IC)** de chaque colonne, c'est-à-dire la probabilité que deux lettres tirées au hasard dans la colonne soient identiques :

```
IC = Σ n_i (n_i − 1) / (N (N − 1))      n_i : nombre de fois où la lettre i apparaît, N : nombre de lettres
```

- Si L est la bonne longueur, chaque colonne est un français décalé : l'IC vaut environ **0,078**, comme pour du français.
- Sinon, les colonnes mélangent plusieurs décalages et les fréquences s'aplatissent : l'IC vaut environ **0,045**, proche du hasard (1/26 ≈ 0,038).

L'outil retient la plus petite L dont l'IC moyen dépasse **0,065**. Il affiche aussi le début du texte déchiffré pour chaque L, ce qui permet de vérifier à l'œil :

![Bonus](docs/captures/3-bonus.png)

---

## 3. Brique 1 · César, substitution, transposition (TP 1)

Ici, tous les textes sont ramenés à la convention du TP 1 : majuscules A à Z, sans espaces, sans accents ni ponctuation.

| Chiffrement | Module | Principe |
|---|---|---|
| César | `cesar.py` | `C = (M + k) mod 26`. La force brute teste les 25 clés. |
| Substitution | `substitution.py` | La clé est un alphabet de 26 lettres : A devient la 1re lettre de la clé, B la 2e… Pour déchiffrer, on utilise la table inverse. La clé est vérifiée (26 lettres, toutes différentes). |
| Transposition | `transposition.py` | On écrit le message en lignes sous le mot-clé, en complétant la dernière ligne par des X. On lit ensuite les colonnes de haut en bas, dans l'ordre alphabétique des lettres du mot-clé (en cas de lettre répétée, la plus à gauche d'abord). |
| Trois couches | `couches.py` | On retire les couches dans l'ordre inverse du chiffrement, en testant les 25 clés César à travers toutes les couches. |

**Choisir automatiquement la clé César** (`analyse.py` et `couches.py`). Chaque candidat reçoit un score : un test du χ² par rapport aux fréquences du français, plus un bonus pour les mots courants. Sur un message très court comme le nôtre (10 lettres), les fréquences ne veulent rien dire. L'outil utilise donc un second indice : avec la bonne clé, le texte se termine par les X de bourrage juste après le retrait de la transposition.

---

## 4. Structure du projet et tests

```
cryptobox/
├── cryptobox/
│   ├── utils.py          # alphabet, majuscules / suppression des accents, normalisation
│   ├── cesar.py          # César + force brute                         (brique 1)
│   ├── substitution.py   # substitution mono-alphabétique              (brique 1)
│   ├── transposition.py  # transposition par colonnes                  (brique 1)
│   ├── couches.py        # message à plusieurs couches                 (brique 1)
│   ├── vigenere.py       # Vigenère, casseur, indice de coïncidence    (brique 2)
│   ├── analyse.py        # fréquences du français, score de lisibilité
│   └── cli.py            # ligne de commande et menu interactif
├── sujets/tp2-groupe39/  # textes chiffrés de notre sujet
├── docs/captures/        # captures d'écran du README
└── tests/test_cryptobox.py
```

Pour lancer les tests :

```bash
python -m unittest discover -s tests -v
```

![Tests](docs/captures/4-tests.png)

Les 20 tests couvrent :

- tous les exemples des sujets (`BONJOUR`, `ATTAQUE`, `RENDEZVOUSAMIDI`, `ATTAQUE A L'AUBE`, `LA CLE, 14H`) ;
- les conventions de Vigenère (accents, ponctuation recopiée, clé qui n'avance pas sur les espaces) ;
- des allers-retours avec des clés aléatoires ;
- le casseur sur **d'autres clés** que celles du sujet : des textes français sont rechiffrés avec des clés aléatoires de 2 à 10 lettres, et le casseur doit les retrouver, avec la longueur connue comme inconnue.

---

## 5. Réponses aux challenges

### TP 1 · Message à trois couches

- Message : `VLRNDLFFJN`. Chiffré par substitution (`RXFKPLANTSUVDBZEGQWCYOIMHJ`), puis transposition (`CHIEN`), puis César.
- Clé César retrouvée : **k = 16**. Message déchiffré : `CHENILLEBB` (les `BB` sont les X de bourrage passés par la substitution inverse).
- **Flag : `BSD{CHENILLE}`**

### TP 2 · Vigenère

| Question | Commande | Réponse |
|---|---|---|
| Flag Vigenère (clé `YQZTFP`) | `python -m cryptobox vigenere dechiffrer -k YQZTFP -f sujets/tp2-groupe39/flag.txt` | **`SHABHNPW`** |
| Flag casseur (L = 6) | `python -m cryptobox vigenere casser -L 6 -f sujets/tp2-groupe39/casseur.txt` | clé **`ADHEUO`** |
| Bonus (L inconnue) | `python -m cryptobox vigenere casser -f sujets/tp2-groupe39/bonus.txt` | longueur **5**, clé **`FJCYG`** |

Le texte du casseur parle du principe de Kerckhoffs, d'un voyage en train de nuit, de l'histoire de la cryptographie et de la préparation du café. Le texte bonus parle de la protection des données personnelles, du chiffrement des disques, des mots de passe et du football dans le quartier.

---

## Auteurs

Binôme 39 :
- Aibeche Nedjm
- Laib Mohamed
