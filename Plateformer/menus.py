# Importations nécessaires pour la gestion des menus.

import pygame, sys
from config import bouton_A, bouton_B, VISI_START, VISI_SELECT
from controles import lire_navigation_joystick

# Configuration des boutons

boutons_accueil = [
    ("Niveaux", pygame.Rect(387, 240, 250, 55), "niveaux"),
    ("Sauvegarde", pygame.Rect(387, 325, 250, 55), "sauvegarde"),
    ("Quitter", pygame.Rect(387, 410, 250, 55), "quitter"),
    ("A", pygame.Rect(20, 20, 40, 40), "admin")
]

boutons_sauvegarde = [
    ("Nouvelle sauvegarde", pygame.Rect(312, 260, 400, 55), "reset"),
    ("Retour", pygame.Rect(412, 350, 200, 55), "retour")
]

boutons_pause = [
    ("Reprendre", pygame.Rect(387, 230, 250, 55), "reprendre"),
    ("Niveaux", pygame.Rect(387, 315, 250, 55), "niveaux"),
    ("Accueil", pygame.Rect(387, 400, 250, 55), "accueil")
]

def creer_boutons_niveaux(nb_niveaux: int) -> list:
    """Génère la grille des boutons de niveaux + le bouton Retour."""
    boutons = []
    for i in range(nb_niveaux):
        col = i % 4
        ligne = i // 4
        x = 162 + col * 180
        y = 200 + ligne * 90
        boutons.append((f"Niv {i + 1}", pygame.Rect(x, y, 150, 60), i))
    boutons.append(("Retour", pygame.Rect(412, 480, 200, 55), "retour"))
    return boutons

# Affichage des menus

def afficher_fond_menu(screen, titre: str, fond_img, fond_surface=None):
    """Affiche le fond du menu avec un voile semi-transparent et le titre."""
    font1 = pygame.font.Font(None, 74)
    text = font1.render(titre, True, (255, 255, 255))
    text_rect = text.get_rect(center=(512, 120))
    voile = pygame.Surface((1024, 576))
    voile.set_alpha(140)

    screen.blit(fond_surface if fond_surface is not None else fond_img, (0, 0))
    screen.blit(voile, (0, 0))
    screen.blit(text, text_rect)

def dessiner_bouton(screen, texte: str, rect: pygame.Rect, est_selectionne: bool, est_verrouille: bool = False, est_rond: bool = False):
    """Dessine un bouton rectangulaire ou rond, avec un affichage différent si sélectionné ou verrouillé."""
    font = pygame.font.Font(None, 28 if est_rond else 50)

    if est_verrouille:
        couleur_fond = (40, 40, 40)
        couleur_texte = (110, 110, 110)
    else:
        couleur_fond = (70, 70, 70) if est_selectionne else (25, 25, 25)
        couleur_texte = (255, 255, 255)

    if est_rond:
        rayon = rect.width // 2
        pygame.draw.circle(screen, couleur_fond, rect.center, rayon)
        if est_selectionne:
            pygame.draw.circle(screen, (255, 255, 255), rect.center, rayon, width=3)
    else:
        pygame.draw.rect(screen, couleur_fond, rect, border_radius=8)
        if est_selectionne:
            couleur_bord = (120, 120, 120) if est_verrouille else (255, 255, 255)
            pygame.draw.rect(screen, couleur_bord, rect, width=3, border_radius=8)

    if texte:
        text_surf = font.render(texte, True, couleur_texte)
        text_rect = text_surf.get_rect(center=rect.center)
        screen.blit(text_surf, text_rect)

def victory(screen):
    """Affiche un message de victoire à l'écran avec un fond semi-transparent."""
    font = pygame.font.Font(None, 74)
    text = font.render("Gagné !", True, (255, 255, 255))
    text_rect = text.get_rect(center=(512, 288))
    fond = pygame.Surface((1024, 576))
    fond.set_alpha(128)
    screen.blit(fond, (0, 0))
    screen.blit(text, text_rect)

def fin_jeu(screen):
    """Affiche un message de fin de jeu à l'écran avec un fond semi-transparent."""
    font = pygame.font.Font(None, 74)
    text = font.render("Bravo vous avez fini le jeu !", True, (255, 255, 255))
    text_rect = text.get_rect(center=(512, 288))
    fond = pygame.Surface((1024, 576))
    fond.set_alpha(128)
    screen.blit(fond, (0, 0))
    screen.blit(text, text_rect)

# Navigation

def gerer_navigation_menu(boutons: list, index_actuel: int, controller, dernier_mouv: int, start_fait_retour: bool = False):
    """
    Gère souris, clavier, croix directionnelle et joystick pour n'importe quel menu.
    Retourne : (nouvel_index, valider, retour, dernier_mouv)
    """
    mouv_joy, dernier_mouv = lire_navigation_joystick(controller, dernier_mouv)
    if mouv_joy != 0:
        index_actuel = (index_actuel + mouv_joy) % len(boutons)

    valider = False
    retour = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.MOUSEMOTION:
            for i, (_, rect, _) in enumerate(boutons):
                if rect.collidepoint(event.pos):
                    index_actuel = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (_, rect, _) in enumerate(boutons):
                if rect.collidepoint(event.pos):
                    index_actuel = i
                    valider = True
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_LEFT):
                index_actuel = (index_actuel - 1) % len(boutons)
            elif event.key in (pygame.K_DOWN, pygame.K_RIGHT):
                index_actuel = (index_actuel + 1) % len(boutons)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                valider = True
            elif event.key == pygame.K_ESCAPE:
                retour = True
        elif event.type == pygame.JOYHATMOTION:
            hat_x, hat_y = event.value
            if hat_y == 1 or hat_x == -1:
                index_actuel = (index_actuel - 1) % len(boutons)
            elif hat_y == -1 or hat_x == 1:
                index_actuel = (index_actuel + 1) % len(boutons)
        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button == bouton_A or (event.button == VISI_START and not start_fait_retour):
                valider = True
            elif event.button in (bouton_B, VISI_SELECT) or (event.button == VISI_START and start_fait_retour):
                retour = True

    return index_actuel, valider, retour, dernier_mouv

def deplacer_index_grille(index_actuel: int, nb_niveaux: int, dx: int, dy: int, colonnes: int = 4) -> int:
    """Calcule le nouvel index dans la grille des niveaux + bouton Retour."""
    index_retour = nb_niveaux
    total = nb_niveaux + 1

    # Gauche / Droite : on garde le passage à la ligne classique
    if dx != 0:
        return (index_actuel + dx) % total

    # Bas
    if dy == 1:
        if index_actuel == index_retour:
            return 0  # Depuis Retour -> 1ère ligne (Niv 1)
        nouvel_index = index_actuel + colonnes
        return nouvel_index if nouvel_index < nb_niveaux else index_retour

    # Haut
    if dy == -1:
        if index_actuel == index_retour:
            return ((nb_niveaux - 1) // colonnes) * colonnes  # Depuis Retour -> début de la dernière ligne
        nouvel_index = index_actuel - colonnes
        return nouvel_index if nouvel_index >= 0 else index_retour

    return index_actuel