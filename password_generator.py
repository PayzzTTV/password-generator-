import random  # Génération de nombres/choix aléatoires pour construire les mots de passe
import string  # Constantes de caractères prêtes à l'emploi (ascii_lowercase, digits, punctuation…)
import json    # Sérialisation/désérialisation de l'historique au format JSON
import os      # Vérification de l'existence du fichier d'historique sur le disque

# Profils de sécurité prédéfinis.
# Chaque profil définit la longueur du mot de passe et les types de caractères autorisés.
PROFILES = {
    "faible": {           # Profil minimal : lettres minuscules uniquement, 8 caractères
        "longueur": 8,    # Longueur maximale : 8 caractères (très courte, vulnérable aux attaques par force brute)
        "minuscules": True,   # Seules les lettres minuscules sont autorisées (26 symboles possibles)
        "majuscules": False,  # Pas de majuscules → entropie réduite
        "chiffres": False,    # Pas de chiffres → entropie réduite
        "symboles": False,    # Pas de symboles → entropie réduite
    },
    "moyen": {            # Profil intermédiaire : lettres + chiffres, 12 caractères
        "longueur": 12,   # 12 caractères offrent un espace de recherche plus grand qu'un profil faible
        "minuscules": True,   # Lettres minuscules incluses
        "majuscules": True,   # Lettres majuscules incluses → +26 symboles, hausse l'entropie
        "chiffres": True,     # Chiffres 0-9 inclus → +10 symboles supplémentaires
        "symboles": False,    # Pas de symboles spéciaux (compatible avec la plupart des formulaires)
    },
    "fort": {             # Profil robuste : tous les types de caractères, 16 caractères
        "longueur": 16,   # 16 caractères : résistant aux attaques par force brute modernes
        "minuscules": True,   # Lettres minuscules incluses
        "majuscules": True,   # Lettres majuscules incluses
        "chiffres": True,     # Chiffres inclus
        "symboles": True,     # Symboles de ponctuation inclus → entropie maximale pour cette longueur
    },
    "extreme": {          # Profil maximal : tous les types de caractères, 24 caractères
        "longueur": 24,   # 24 caractères : entropie très élevée, pratiquement impossible à casser
        "minuscules": True,   # Lettres minuscules incluses
        "majuscules": True,   # Lettres majuscules incluses
        "chiffres": True,     # Chiffres inclus
        "symboles": True,     # Symboles inclus → pool de ~95 caractères distincts
    },
}

# Fichier JSON dans lequel l'historique persistant est sauvegardé.
HISTORIQUE_FICHIER = "historique.json"  # Chemin relatif au répertoire de travail courant


class PasswordGenerator:
    """Générateur de mots de passe basé sur un profil de sécurité."""

    def __init__(self, profil):
        """Initialise le générateur avec le profil donné.

        Args:
            profil (str): Nom du profil parmi les clés de PROFILES.

        Raises:
            ValueError: Si le profil fourni n'existe pas dans PROFILES.
        """
        if profil not in PROFILES:  # Validation stricte : interdit tout profil non déclaré
            raise ValueError(f"Profil inconnu : {profil}. Choisissez parmi {list(PROFILES.keys())}")
        self.profil = profil                    # Nom du profil retenu pour les métadonnées de l'historique
        self.regles = PROFILES[profil]          # Règles associées au profil choisi (longueur, types de caractères)
        self.pool = self._build_pool()          # Ensemble de caractères utilisables, calculé une seule fois
        self.historique = []                    # Historique en mémoire pour la session courante (non persistant)

    def _build_pool(self):
        """Construit la liste de caractères disponibles selon les règles du profil.

        Returns:
            list[str]: Liste de caractères utilisables pour la génération.
        """
        pool = []  # Démarre avec un pool vide, puis ajoute les catégories activées
        if self.regles["minuscules"]:
            pool += list(string.ascii_lowercase)   # a-z → 26 caractères
        if self.regles["majuscules"]:
            pool += list(string.ascii_uppercase)   # A-Z → 26 caractères supplémentaires
        if self.regles["chiffres"]:
            pool += list(string.digits)            # 0-9 → 10 caractères supplémentaires
        if self.regles["symboles"]:
            pool += list(string.punctuation)       # !"#$%&'()*+,-./:;<=>?@[\]^_`{|}~ → 32 caractères
        return pool  # Taille du pool détermine l'entropie par caractère (log2(|pool|) bits)

    def generer(self, nom=""):
        """Génère un mot de passe aléatoire et l'ajoute à l'historique de session.

        Args:
            nom (str): Étiquette optionnelle pour identifier le mot de passe (ex: "Netflix").

        Returns:
            str: Le mot de passe généré.
        """
        longueur = self.regles["longueur"]  # Longueur cible définie par le profil
        mot_de_passe = "".join(random.choices(self.pool, k=longueur))  # Tirage avec remise : chaque position est indépendante
        # Enregistrement dans l'historique de session (dict avec métadonnées)
        entree = {"nom": nom, "profil": self.profil, "mot_de_passe": mot_de_passe}
        self.historique.append(entree)  # Ajout en fin de liste (ordre chronologique)
        return mot_de_passe

    def afficher_historique(self):
        """Affiche tous les mots de passe générés durant la session en cours."""
        if not self.historique:  # Garde-fou : rien à afficher si aucun mot de passe n'a été généré
            print("Aucun mot de passe généré cette session.")
            return
        print("\n--- Historique de la session ---")
        for i, entree in enumerate(self.historique, 1):  # Numérotation à partir de 1 pour l'affichage
            label = f" ({entree['nom']})" if entree.get("nom") else ""  # Affiche le nom seulement s'il est non vide
            print(f"  {i}. [{entree['profil']}]{label} {entree['mot_de_passe']}")
        print("--------------------------------")

    def sauvegarder(self):
        """Sauvegarde l'historique de session dans le fichier JSON persistant.

        Si le fichier existe déjà, les nouvelles entrées sont ajoutées à la suite
        des entrées existantes (append).
        """
        historique_global = []  # Sera rempli avec le contenu existant avant fusion
        # Chargement de l'historique existant s'il existe (pour ne pas écraser les sessions précédentes)
        if os.path.exists(HISTORIQUE_FICHIER):
            with open(HISTORIQUE_FICHIER, "r", encoding="utf-8") as f:
                historique_global = json.load(f)  # Désérialise le JSON en liste Python
        # Ajout des entrées de la session courante à la suite de l'historique global
        historique_global.extend(self.historique)
        with open(HISTORIQUE_FICHIER, "w", encoding="utf-8") as f:
            json.dump(historique_global, f, indent=2, ensure_ascii=False)  # indent=2 : JSON lisible ; ensure_ascii=False : conserve les accents
        print(f"Historique sauvegardé dans '{HISTORIQUE_FICHIER}' ({len(self.historique)} entrée(s) ajoutée(s)).")


def afficher_historique_global():
    """Affiche les 5 dernières entrées de l'historique global (fichier JSON)."""
    if not os.path.exists(HISTORIQUE_FICHIER):  # Limite : aucun fichier → pas d'historique consultable
        print("Aucun historique global trouvé.")
        return
    with open(HISTORIQUE_FICHIER, "r", encoding="utf-8") as f:
        historique_global = json.load(f)  # Charge la totalité de l'historique en mémoire
    if not historique_global:  # Fichier présent mais vide (liste JSON [])
        print("L'historique global est vide.")
        return
    # On ne prend que les 5 dernières entrées (limite arbitraire pour ne pas surcharger l'affichage)
    derniers = historique_global[-5:]  # Slicing négatif : 5 derniers éléments de la liste
    print("\n--- 5 dernières entrées (historique global) ---")
    for i, entree in enumerate(derniers, 1):  # Numérotation relative aux 5 entrées sélectionnées
        label = f" ({entree['nom']})" if entree.get("nom") else ""  # Nom optionnel entre parenthèses
        print(f"  {i}. [{entree['profil']}]{label} {entree['mot_de_passe']}")
    print("-----------------------------------------------")


def choisir_profil():
    """Affiche les profils disponibles et demande à l'utilisateur d'en choisir un.

    Boucle jusqu'à ce qu'un profil valide soit saisi.

    Returns:
        str: Nom du profil choisi par l'utilisateur.
    """
    print("\nProfils disponibles :")
    for nom, regles in PROFILES.items():  # Itère sur le dict PROFILES pour afficher chaque profil
        print(f"  - {nom} : longueur={regles['longueur']}, "
              f"min={'oui' if regles['minuscules'] else 'non'}, "
              f"maj={'oui' if regles['majuscules'] else 'non'}, "
              f"chiffres={'oui' if regles['chiffres'] else 'non'}, "
              f"symboles={'oui' if regles['symboles'] else 'non'}")
    while True:  # Boucle infinie : répète la demande tant que la saisie est invalide
        choix = input("Choisissez un profil : ").strip().lower()  # .strip() supprime les espaces, .lower() normalise la casse
        if choix in PROFILES:  # Validation : le profil doit exister dans le dictionnaire
            return choix  # Sortie de la boucle avec le profil valide
        print(f"Profil invalide. Choisissez parmi : {', '.join(PROFILES.keys())}")  # Rappel des choix possibles


def menu():
    """Point d'entrée interactif : affiche le menu principal et gère les actions utilisateur."""
    print("=== Générateur de mots de passe ===")
    profil = choisir_profil()           # Sélection du profil avant toute génération
    generateur = PasswordGenerator(profil)  # Instanciation unique du générateur pour toute la session
    print(f"\nProfil '{profil}' chargé.")

    while True:  # Boucle principale du menu : tourne jusqu'à un choix de sortie (4 ou 5)
        print("\n--- Menu ---")
        print("  1. Générer un mot de passe")
        print("  2. Voir l'historique de la session")
        print("  3. Voir l'historique global (5 dernières entrées)")
        print("  4. Sauvegarder et quitter")
        print("  5. Quitter sans sauvegarder")
        choix = input("Votre choix : ").strip()  # .strip() évite les erreurs dues aux espaces accidentels

        if choix == "1":
            nom = input("Nom du mot de passe (ex: Netflix, laisser vide si aucun) : ").strip()
            mdp = generateur.generer(nom=nom)  # Génère et stocke en mémoire
            label = f" pour '{nom}'" if nom else ""  # Personnalise le message si un nom a été saisi
            print(f"Mot de passe généré{label} : {mdp}")
        elif choix == "2":
            generateur.afficher_historique()   # Affiche uniquement les mots de passe de la session courante
        elif choix == "3":
            afficher_historique_global()        # Lit le fichier JSON et affiche les 5 derniers enregistrements
        elif choix == "4":
            generateur.sauvegarder()            # Écrit la session dans le fichier JSON avant de quitter
            print("Au revoir !")
            break  # Sort de la boucle → fin du programme
        elif choix == "5":
            print("Quitter sans sauvegarder. Au revoir !")
            break  # Sort sans appeler sauvegarder() → l'historique de session est perdu
        else:
            print("Option invalide. Entrez un chiffre entre 1 et 5.")  # Limite : seuls les choix 1-5 sont acceptés


if __name__ == "__main__":
    menu()  # Lance le programme uniquement si ce fichier est exécuté directement (pas importé comme module)
