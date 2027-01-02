# Importation du module os pour la gestion des fichiers de sauvegarde.

import os

# Gestion du fichier de sauvegarde du jeu. Le fichier sauvegarde.txt contient l'index du niveau maximal débloqué par le joueur.

FICHIER_SAVE = "sauvegarde.txt"

def charger_sauvegarde() -> int:
    """Lit le niveau maximum débloqué. Crée le fichier sauvegarde.txt à 0 s'il n'existe pas."""
    if not os.path.exists(FICHIER_SAVE):
        creer_nouvelle_sauvegarde()
        return 0
    try:
        with open(FICHIER_SAVE, "r") as f:
            return int(f.read().strip())
    except ValueError:
        # Sécurité si le fichier a été corrompu ou vidé manuellement
        creer_nouvelle_sauvegarde()
        return 0

def sauvegarder_progression(niveau_max: int):
    """Écrit le nouvel index maximal débloqué dans le fichier txt."""
    with open(FICHIER_SAVE, "w") as f:
        f.write(str(niveau_max))

def creer_nouvelle_sauvegarde() -> int:
    """Supprime l'ancienne sauvegarde (si elle existe) et en crée une neuve à 0."""
    if os.path.exists(FICHIER_SAVE):
        os.remove(FICHIER_SAVE)
    sauvegarder_progression(0)
    return 0