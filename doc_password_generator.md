# Documentation — password_generator.py

## Description générale

Ce module Python fournit un **générateur de mots de passe interactif** en ligne de commande.
L'utilisateur choisit un profil de sécurité, génère autant de mots de passe qu'il le souhaite, et peut sauvegarder un historique persistant au format JSON.

---

## Constantes

### `PROFILES`
Dictionnaire des profils de sécurité disponibles. Chaque clé est un nom de profil, chaque valeur un dictionnaire de règles.

| Profil   | Longueur | Minuscules | Majuscules | Chiffres | Symboles |
|----------|----------|------------|------------|----------|----------|
| faible   | 8        | oui        | non        | non      | non      |
| moyen    | 12       | oui        | oui        | oui      | non      |
| fort     | 16       | oui        | oui        | oui      | oui      |
| extreme  | 24       | oui        | oui        | oui      | oui      |

### `HISTORIQUE_FICHIER`
Nom du fichier JSON utilisé pour la persistance de l'historique global.
Valeur par défaut : `"historique.json"` (créé dans le répertoire courant).

---

## Classe `PasswordGenerator`

Générateur de mots de passe configuré par un profil de sécurité.

### `__init__(self, profil: str)`
Initialise le générateur.

- **Paramètres**
  - `profil` — nom du profil à utiliser (doit être une clé de `PROFILES`).
- **Lève** `ValueError` si le profil est inconnu.
- **Attributs créés**
  - `self.profil` — nom du profil.
  - `self.regles` — dictionnaire des règles du profil.
  - `self.pool` — liste des caractères utilisables (construit via `_build_pool`).
  - `self.historique` — liste des mots de passe générés durant la session.

---

### `_build_pool(self) -> list[str]`
Construit la liste des caractères disponibles à partir des règles du profil.

| Règle activée | Caractères ajoutés              |
|---------------|---------------------------------|
| minuscules    | `a-z`                           |
| majuscules    | `A-Z`                           |
| chiffres      | `0-9`                           |
| symboles      | `!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~` |

**Retourne** une `list[str]`.

---

### `generer(self, nom: str = "") -> str`
Génère un mot de passe aléatoire de la longueur définie par le profil.

- **Paramètres**
  - `nom` *(optionnel)* — étiquette associée au mot de passe (ex : `"Netflix"`).
- **Retourne** le mot de passe généré (`str`).
- **Effet de bord** : ajoute l'entrée `{nom, profil, mot_de_passe}` à `self.historique`.

---

### `afficher_historique(self)`
Affiche dans le terminal tous les mots de passe générés depuis le démarrage de la session.
Si aucun mot de passe n'a encore été généré, affiche un message informatif.

---

### `sauvegarder(self)`
Sauvegarde l'historique de la session dans `HISTORIQUE_FICHIER` (JSON).
Si le fichier existe déjà, les nouvelles entrées sont **ajoutées** à la suite des entrées existantes (pas d'écrasement).

**Format d'une entrée JSON :**
```json
{
  "nom": "Netflix",
  "profil": "fort",
  "mot_de_passe": "aB3#kLm9!qRz7^Yw"
}
```

---

## Fonctions standalone

### `afficher_historique_global()`
Lit `HISTORIQUE_FICHIER` et affiche les **5 dernières entrées** de l'historique persistant.
Affiche un message si le fichier n'existe pas ou est vide.

---

### `choisir_profil() -> str`
Affiche la liste des profils disponibles avec leurs caractéristiques, puis demande à l'utilisateur d'en saisir un.
Boucle jusqu'à obtenir une saisie valide.

**Retourne** le nom du profil choisi.

---

### `menu()`
Point d'entrée interactif principal. Gère la boucle du menu avec les options suivantes :

| Option | Action                                              |
|--------|-----------------------------------------------------|
| 1      | Générer un mot de passe (avec étiquette optionnelle) |
| 2      | Afficher l'historique de la session                 |
| 3      | Afficher les 5 dernières entrées de l'historique global |
| 4      | Sauvegarder l'historique et quitter                 |
| 5      | Quitter sans sauvegarder                            |

---

## Utilisation

```bash
python password_generator.py
```

Exemple de session :
```
=== Générateur de mots de passe ===

Profils disponibles :
  - faible : longueur=8, min=oui, maj=non, chiffres=non, symboles=non
  - moyen  : longueur=12, ...
  - fort   : longueur=16, ...
  - extreme: longueur=24, ...
Choisissez un profil : fort

Profil 'fort' chargé.

--- Menu ---
  1. Générer un mot de passe
  ...
Votre choix : 1
Nom du mot de passe (ex: Netflix, laisser vide si aucun) : GitHub
Mot de passe généré pour 'GitHub' : aB3#kLm9!qRz7^Yw
```

---

## Dépendances

Modules de la bibliothèque standard Python uniquement :

| Module   | Usage                                      |
|----------|--------------------------------------------|
| `random` | Génération aléatoire des mots de passe     |
| `string` | Jeux de caractères (ascii, digits, punctuation) |
| `json`   | Lecture/écriture de l'historique persistant |
| `os`     | Vérification de l'existence du fichier JSON |
