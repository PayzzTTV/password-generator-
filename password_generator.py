import random
import string
import json
import os

# Profils de sécurité prédéfinis.
# Chaque profil définit la longueur du mot de passe et les types de caractères autorisés.
PROFILES = {
    "faible": {
        "longueur": 8,
        "minuscules": True,
        "majuscules": False,
        "chiffres": False,
        "symboles": False,
    },
    "moyen": {
        "longueur": 12,
        "minuscules": True,
        "majuscules": True,
        "chiffres": True,
        "symboles": False,
    },
    "fort": {
        "longueur": 16,
        "minuscules": True,
        "majuscules": True,
        "chiffres": True,
        "symboles": True,
    },
    "extreme": {
        "longueur": 24,
        "minuscules": True,
        "majuscules": True,
        "chiffres": True,
        "symboles": True,
    },
}

# Fichier JSON dans lequel l'historique persistant est sauvegardé.
HISTORIQUE_FICHIER = "historique.json"


class PasswordGenerator:
    """Générateur de mots de passe basé sur un profil de sécurité."""

    def __init__(self, profil):
        """Initialise le générateur avec le profil donné.

        Args:
            profil (str): Nom du profil parmi les clés de PROFILES.

        Raises:
            ValueError: Si le profil fourni n'existe pas dans PROFILES.
        """
        if profil not in PROFILES:
            raise ValueError(f"Profil inconnu : {profil}. Choisissez parmi {list(PROFILES.keys())}")
        self.profil = profil
        self.regles = PROFILES[profil]          # Règles associées au profil choisi
        self.pool = self._build_pool()          # Ensemble de caractères utilisables
        self.historique = []                    # Historique en mémoire pour la session courante

    def _build_pool(self):
        """Construit la liste de caractères disponibles selon les règles du profil.

        Returns:
            list[str]: Liste de caractères utilisables pour la génération.
        """
        pool = []
        if self.regles["minuscules"]:
            pool += list(string.ascii_lowercase)   # a-z
        if self.regles["majuscules"]:
            pool += list(string.ascii_uppercase)   # A-Z
        if self.regles["chiffres"]:
            pool += list(string.digits)            # 0-9
        if self.regles["symboles"]:
            pool += list(string.punctuation)       # !"#$%&'()*+,-./:;<=>?@[\]^_`{|}~
        return pool

    def generer(self, nom=""):
        """Génère un mot de passe aléatoire et l'ajoute à l'historique de session.

        Args:
            nom (str): Étiquette optionnelle pour identifier le mot de passe (ex: "Netflix").

        Returns:
            str: Le mot de passe généré.
        """
        longueur = self.regles["longueur"]
        mot_de_passe = "".join(random.choices(self.pool, k=longueur))
        # Enregistrement dans l'historique de session
        entree = {"nom": nom, "profil": self.profil, "mot_de_passe": mot_de_passe}
        self.historique.append(entree)
        return mot_de_passe

    def afficher_historique(self):
        """Affiche tous les mots de passe générés durant la session en cours."""
        if not self.historique:
            print("Aucun mot de passe généré cette session.")
            return
        print("\n--- Historique de la session ---")
        for i, entree in enumerate(self.historique, 1):
            label = f" ({entree['nom']})" if entree.get("nom") else ""
            print(f"  {i}. [{entree['profil']}]{label} {entree['mot_de_passe']}")
        print("--------------------------------")

    def sauvegarder(self):
        """Sauvegarde l'historique de session dans le fichier JSON persistant.

        Si le fichier existe déjà, les nouvelles entrées sont ajoutées à la suite
        des entrées existantes (append).
        """
        historique_global = []
        # Chargement de l'historique existant s'il existe
        if os.path.exists(HISTORIQUE_FICHIER):
            with open(HISTORIQUE_FICHIER, "r", encoding="utf-8") as f:
                historique_global = json.load(f)
        # Ajout des entrées de la session courante
        historique_global.extend(self.historique)
        with open(HISTORIQUE_FICHIER, "w", encoding="utf-8") as f:
            json.dump(historique_global, f, indent=2, ensure_ascii=False)
        print(f"Historique sauvegardé dans '{HISTORIQUE_FICHIER}' ({len(self.historique)} entrée(s) ajoutée(s)).")


def afficher_historique_global():
    """Affiche les 5 dernières entrées de l'historique global (fichier JSON)."""
    if not os.path.exists(HISTORIQUE_FICHIER):
        print("Aucun historique global trouvé.")
        return
    with open(HISTORIQUE_FICHIER, "r", encoding="utf-8") as f:
        historique_global = json.load(f)
    if not historique_global:
        print("L'historique global est vide.")
        return
    # On ne prend que les 5 dernières entrées
    derniers = historique_global[-5:]
    print("\n--- 5 dernières entrées (historique global) ---")
    for i, entree in enumerate(derniers, 1):
        label = f" ({entree['nom']})" if entree.get("nom") else ""
        print(f"  {i}. [{entree['profil']}]{label} {entree['mot_de_passe']}")
    print("-----------------------------------------------")


def choisir_profil():
    """Affiche les profils disponibles et demande à l'utilisateur d'en choisir un.

    Boucle jusqu'à ce qu'un profil valide soit saisi.

    Returns:
        str: Nom du profil choisi par l'utilisateur.
    """
    print("\nProfils disponibles :")
    for nom, regles in PROFILES.items():
        print(f"  - {nom} : longueur={regles['longueur']}, "
              f"min={'oui' if regles['minuscules'] else 'non'}, "
              f"maj={'oui' if regles['majuscules'] else 'non'}, "
              f"chiffres={'oui' if regles['chiffres'] else 'non'}, "
              f"symboles={'oui' if regles['symboles'] else 'non'}")
    while True:
        choix = input("Choisissez un profil : ").strip().lower()
        if choix in PROFILES:
            return choix
        print(f"Profil invalide. Choisissez parmi : {', '.join(PROFILES.keys())}")


def menu():
    """Point d'entrée interactif : affiche le menu principal et gère les actions utilisateur."""
    print("=== Générateur de mots de passe ===")
    profil = choisir_profil()
    generateur = PasswordGenerator(profil)
    print(f"\nProfil '{profil}' chargé.")

    while True:
        print("\n--- Menu ---")
        print("  1. Générer un mot de passe")
        print("  2. Voir l'historique de la session")
        print("  3. Voir l'historique global (5 dernières entrées)")
        print("  4. Sauvegarder et quitter")
        print("  5. Quitter sans sauvegarder")
        choix = input("Votre choix : ").strip()

        if choix == "1":
            nom = input("Nom du mot de passe (ex: Netflix, laisser vide si aucun) : ").strip()
            mdp = generateur.generer(nom=nom)
            label = f" pour '{nom}'" if nom else ""
            print(f"Mot de passe généré{label} : {mdp}")
        elif choix == "2":
            generateur.afficher_historique()
        elif choix == "3":
            afficher_historique_global()
        elif choix == "4":
            generateur.sauvegarder()
            print("Au revoir !")
            break
        elif choix == "5":
            print("Quitter sans sauvegarder. Au revoir !")
            break
        else:
            print("Option invalide. Entrez un chiffre entre 1 et 5.")


if __name__ == "__main__":
    menu()
