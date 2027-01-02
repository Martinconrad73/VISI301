# Importation du module pygame pour la gestion des événements liés aux contrôles du jeu. config.py contient les constantes de configuration du jeu.

import pygame
from config import bouton_A, VISI_L2, VISI_START, VISI_SELECT

# On initialise la manette si elle est détectée, sinon on utilisera le clavier.

def init_manette():
    """Initialise et retourne la première manette détectée, ou None."""
    pygame.joystick.init()
    if pygame.joystick.get_count() > 0:
        controller = pygame.joystick.Joystick(0)
        controller.init()
        return controller
    return None

# Lecture des entrées du joueur

def lire_direction(controller) -> int:
    """Retourne -1 (gauche), 1 (droite) ou 0 (immobile), au clavier ou à la manette."""
    if controller is None:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            return -1
        elif keys[pygame.K_RIGHT]:
            return 1
        return 0

    # 1. Croix directionnelle (Xbox de tests)
    if controller.get_numhats() > 0:
        hat_x, _ = controller.get_hat(0)
        if hat_x == -1:
            return -1
        elif hat_x == 1:
            return 1

    # 2. Joysticks (Xbox + Visi 301)
    if controller.get_numaxes() > 1:
        tolerance = 0.5
        axe_0 = controller.get_axis(0)
        axe_1 = controller.get_axis(1)
        if axe_1 < -tolerance or axe_0 < -tolerance:
            return -1
        elif axe_1 > tolerance or axe_0 > tolerance:
            return 1

    return 0

def est_bouton_saut(event, controller) -> bool:
    """Indique si l'événement correspond à une demande de saut."""
    if controller is None:
        return event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE
    return event.type == pygame.JOYBUTTONDOWN and event.button in (bouton_A, VISI_L2)

def est_bouton_pause(event, controller) -> bool:
    """Indique si l'événement correspond à une demande de pause."""
    if controller is None:
        return event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
    return event.type == pygame.JOYBUTTONDOWN and event.button in (VISI_START, VISI_SELECT)

def lire_navigation_joystick(controller, dernier_mouv: int, delai: int = 220):
    """
    Retourne -1 (précédent), +1 (suivant) ou 0 pour les menus, avec anti-rebond.
    Utile pour des menus linéaires. Pour les menus en grille, utilisez lire_navigation_joystick_2d.
    """
    if controller is None or controller.get_numaxes() < 2:
        return 0, dernier_mouv

    maintenant = pygame.time.get_ticks()
    if maintenant - dernier_mouv < delai:
        return 0, dernier_mouv

    axe_0 = controller.get_axis(0)
    axe_1 = controller.get_axis(1)
    seuil = 0.6

    if axe_0 < -seuil or axe_1 < -seuil:
        return -1, maintenant
    elif axe_0 > seuil or axe_1 > seuil:
        return 1, maintenant

    return 0, dernier_mouv

def lire_navigation_joystick_2d(controller, dernier_mouv: int, delai: int = 220):
    """
    Retourne (dx, dy, dernier_mouv) pour naviguer dans une grille au joystick.
    Utile pour les menus en grille. dx = -1 (gauche), 1 (droite), 0 (immobile). dy = -1 (haut), 1 (bas), 0 (immobile).
    """
    if controller is None or controller.get_numaxes() < 2:
        return 0, 0, dernier_mouv

    maintenant = pygame.time.get_ticks()
    if maintenant - dernier_mouv < delai:
        return 0, 0, dernier_mouv

    axe_0 = controller.get_axis(0)
    axe_1 = controller.get_axis(1)
    seuil = 0.6

    # On priorise l'axe le plus incliné pour éviter les mouvements en diagonale
    if abs(axe_0) >= abs(axe_1):
        if axe_0 < -seuil:
            return -1, 0, maintenant
        elif axe_0 > seuil:
            return 1, 0, maintenant
    else:
        if axe_1 < -seuil:
            return 0, -1, maintenant
        elif axe_1 > seuil:
            return 0, 1, maintenant

    return 0, 0, dernier_mouv