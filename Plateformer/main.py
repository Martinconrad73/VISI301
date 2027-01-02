# Import des modules nécessaires

import pygame, sys
from joyaux import Joyaux
from niveau import tableau_niveau, tableau_joyau, get_niveau
from sauvegarde import charger_sauvegarde, sauvegarder_progression, creer_nouvelle_sauvegarde
from config import *
from controles import init_manette, lire_direction, est_bouton_saut, est_bouton_pause, lire_navigation_joystick, lire_navigation_joystick_2d
from menus import (
    boutons_accueil, boutons_sauvegarde, boutons_pause, # Variables
    creer_boutons_niveaux, afficher_fond_menu, dessiner_bouton, victory, fin_jeu, gerer_navigation_menu, deplacer_index_grille # Fonctions
)
from joueur import Joueur

# Initialisation

def init_niveau():
    """Initialise le niveau actuel, les plateformes et les joyaux."""
    global niveau_actuelle, couleur_plat_actu, bleu_actif, joyau
    niveau_actuelle = get_niveau(num_niveau)
    joyau = []
    if tableau_joyau[num_niveau] != 0:
        j = Joyaux(tableau_joyau[num_niveau][0], tableau_joyau[num_niveau][1])
        j.cree_joyau()
        joyau.append(j)

    joueur.reinitialiser()

    couleur_plat_actu = {"rouge": [], "bleu": [], "jaune": []}
    for i in niveau_actuelle:
        i.cree_plat()
        couleur_plat_actu[i.get_couleur()].append(i.get_plat())
    bleu_actif = True

# Initialisation de Pygame et création de la fenêtre

pygame.init()
controller = init_manette()

# Définition des variables du jeu

screen = pygame.display.set_mode(taille_originale, pygame.SCALED | pygame.RESIZABLE | pygame.FULLSCREEN)
clock = pygame.time.Clock()
dt = 0
joueur = Joueur()

# Textures, fond et pré-chargement des sprites du joueur

fond_img = pygame.transform.scale(pygame.image.load("img/img_decor/fond.png").convert(), taille_originale)
sol_img = pygame.transform.scale(pygame.image.load("img/img_decor/sol.png").convert_alpha(), (200, 50))
lave_img = pygame.transform.scale(pygame.image.load("img/img_decor/lave.png").convert_alpha(), (824, 50))

# Les rectangles du sol

spawn_floor_rect = pygame.Rect(0, 526, 200, 50)
lava_rect = pygame.Rect(200, 526, 824, 50)
num_niveau = 0
init_niveau() # On initialise le niveau 0

# Gestion de la sauvegarde et du mode admin

niveau_max_debloque = charger_sauvegarde()
mode_admin = False
message_save = ""

# Création des boutons de niveaux (pour le menu Niveaux et Admin)

boutons_niveaux = creer_boutons_niveaux(len(tableau_niveau))

# Variables d'état et de navigation

etat = "accueil"       # "accueil", "niveaux", "sauvegarde", "jeu" ou "pause"
index_accueil = 0
index_niveaux = 0
index_sauvegarde = 0
index_pause = 0
dernier_mouv_menu = 0
fond_pause = None

# ================= BOUCLE PRINCIPALE =================

while True:

    # =====================================================
    # 1. MENU D'ACCUEIL
    # =====================================================
    if etat == "accueil":
        afficher_fond_menu(screen, "Bienvenue dans le jeu !", fond_img)
        index_accueil, valider, retour, dernier_mouv_menu = gerer_navigation_menu(
            boutons_accueil, index_accueil, controller, dernier_mouv_menu
        )

        for i, (texte, rect, action) in enumerate(boutons_accueil):
            dessiner_bouton(screen, texte, rect, i == index_accueil, est_rond=(action == "admin"))

        if retour:
            pygame.quit()
            sys.exit()
        elif valider:
            action = boutons_accueil[index_accueil][2]
            if action == "niveaux":
                mode_admin = False
                etat = "niveaux"
                index_niveaux = 0
                dernier_mouv_menu = pygame.time.get_ticks()
            elif action == "admin":
                mode_admin = True
                etat = "niveaux"
                index_niveaux = 0
                dernier_mouv_menu = pygame.time.get_ticks()
            elif action == "sauvegarde":
                message_save = ""
                etat = "sauvegarde"
                index_sauvegarde = 0
                dernier_mouv_menu = pygame.time.get_ticks()
            elif action == "quitter":
                pygame.quit()
                sys.exit()

        pygame.display.update()
        clock.tick(30)

    # =====================================================
    # 2. MENU DE SÉLECTION DES NIVEAUX (JOUEUR & ADMIN)
    # =====================================================
    elif etat == "niveaux":
        titre_menu = "Sélection (Admin)" if mode_admin else "Sélection du niveau"
        afficher_fond_menu(screen, titre_menu, fond_img)

        nb_niveaux = len(tableau_niveau)
        dx, dy, dernier_mouv_menu = lire_navigation_joystick_2d(controller, dernier_mouv_menu)
        if dx != 0 or dy != 0:
            index_niveaux = deplacer_index_grille(index_niveaux, nb_niveaux, dx, dy)

        valider = False
        retour = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEMOTION:
                for i, (_, rect, _) in enumerate(boutons_niveaux):
                    if rect.collidepoint(event.pos):
                        index_niveaux = i
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, (_, rect, _) in enumerate(boutons_niveaux):
                    if rect.collidepoint(event.pos):
                        index_niveaux = i
                        valider = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    index_niveaux = deplacer_index_grille(index_niveaux, nb_niveaux, -1, 0)
                elif event.key == pygame.K_RIGHT:
                    index_niveaux = deplacer_index_grille(index_niveaux, nb_niveaux, 1, 0)
                elif event.key == pygame.K_UP:
                    index_niveaux = deplacer_index_grille(index_niveaux, nb_niveaux, 0, -1)
                elif event.key == pygame.K_DOWN:
                    index_niveaux = deplacer_index_grille(index_niveaux, nb_niveaux, 0, 1)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    valider = True
                elif event.key == pygame.K_ESCAPE:
                    retour = True
            elif event.type == pygame.JOYHATMOTION:
                hat_x, hat_y = event.value
                if hat_x != 0:
                    index_niveaux = deplacer_index_grille(index_niveaux, nb_niveaux, hat_x, 0)
                elif hat_y != 0:
                    index_niveaux = deplacer_index_grille(index_niveaux, nb_niveaux, 0, -hat_y)
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button in (bouton_A, VISI_START):
                    valider = True
                elif event.button in (bouton_B, VISI_SELECT):
                    retour = True

        for i, (texte, rect, action) in enumerate(boutons_niveaux):
            verrouille = (action != "retour") and (not mode_admin) and (action > niveau_max_debloque)
            dessiner_bouton(screen,texte, rect, i == index_niveaux, verrouille)

        if retour:
            etat = "accueil"
            dernier_mouv_menu = pygame.time.get_ticks()
        elif valider:
            action = boutons_niveaux[index_niveaux][2]
            if action == "retour":
                etat = "accueil"
                dernier_mouv_menu = pygame.time.get_ticks()
            elif mode_admin or action <= niveau_max_debloque:
                num_niveau = action
                init_niveau()
                etat = "jeu"

        pygame.display.update()
        clock.tick(30)

    # =====================================================
    # 3. MENU DE GESTION DE SAUVEGARDE
    # =====================================================
    elif etat == "sauvegarde":
        afficher_fond_menu(screen, "Gestion de la sauvegarde", fond_img)

        # Affichage de la progression actuelle
        font_info = pygame.font.Font(None, 40)
        info_txt = font_info.render(f"Progression actuelle : Niveau {niveau_max_debloque + 1}", True, (220, 220, 220))
        screen.blit(info_txt, info_txt.get_rect(center=(512, 200)))

        if message_save:
            msg_surf = font_info.render(message_save, True, (100, 255, 100))
            screen.blit(msg_surf, msg_surf.get_rect(center=(512, 460)))

        mouv_joy, dernier_mouv_menu = lire_navigation_joystick(controller, dernier_mouv_menu)
        if mouv_joy != 0:
            index_sauvegarde = (index_sauvegarde + mouv_joy) % len(boutons_sauvegarde)

        valider = False
        retour = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEMOTION:
                for i, (_, rect, _) in enumerate(boutons_sauvegarde):
                    if rect.collidepoint(event.pos):
                        index_sauvegarde = i
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, (_, rect, _) in enumerate(boutons_sauvegarde):
                    if rect.collidepoint(event.pos):
                        index_sauvegarde = i
                        valider = True
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_LEFT):
                    index_sauvegarde = (index_sauvegarde - 1) % len(boutons_sauvegarde)
                elif event.key in (pygame.K_DOWN, pygame.K_RIGHT):
                    index_sauvegarde = (index_sauvegarde + 1) % len(boutons_sauvegarde)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    valider = True
                elif event.key == pygame.K_ESCAPE:
                    retour = True
            elif event.type == pygame.JOYHATMOTION:
                hat_x, hat_y = event.value
                if hat_y == 1 or hat_x == -1:
                    index_sauvegarde = (index_sauvegarde - 1) % len(boutons_sauvegarde)
                elif hat_y == -1 or hat_x == 1:
                    index_sauvegarde = (index_sauvegarde + 1) % len(boutons_sauvegarde)
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button in (bouton_A, VISI_START):
                    valider = True
                elif event.button in (bouton_B, VISI_SELECT):
                    retour = True

        for i, (texte, rect, _) in enumerate(boutons_sauvegarde):
            dessiner_bouton(screen, texte, rect, i == index_sauvegarde)

        if retour:
            etat = "accueil"
            dernier_mouv_menu = pygame.time.get_ticks()
        elif valider:
            action = boutons_sauvegarde[index_sauvegarde][2]
            if action == "reset":
                niveau_max_debloque = creer_nouvelle_sauvegarde()
                message_save = "Ancienne sauvegarde supprimée et recréée !"
            elif action == "retour":
                etat = "accueil"
                dernier_mouv_menu = pygame.time.get_ticks()

        pygame.display.update()
        clock.tick(30)

    # =====================================================
    # 4. MENU IN-GAME (PAUSE)
    # =====================================================
    elif etat == "pause":
        afficher_fond_menu(screen, "Pause", fond_img, fond_pause)
        index_pause, valider, reprendre_direct, dernier_mouv_menu = gerer_navigation_menu(
            boutons_pause, index_pause, controller, dernier_mouv_menu, start_fait_retour=True
        )

        for i, (texte, rect, _) in enumerate(boutons_pause):
            dessiner_bouton(screen, texte, rect, i == index_pause)

        if reprendre_direct:
            etat = "jeu"
            clock.tick(60)
            dt = 0
        elif valider:
            action = boutons_pause[index_pause][2]
            if action == "reprendre":
                etat = "jeu"
                clock.tick(60)
                dt = 0
            elif action == "niveaux":
                etat = "niveaux"
                index_niveaux = 0
                dernier_mouv_menu = pygame.time.get_ticks()
            elif action == "accueil":
                etat = "accueil"
                index_accueil = 0
                dernier_mouv_menu = pygame.time.get_ticks()

        pygame.display.update()
        clock.tick(30)

    # =====================================================
    # 5. BOUCLE DE JEU
    # =====================================================
    elif etat == "jeu":
        joyau_present = len(joyau) > 0

        # 1. DÉFINITION DES OBSTACLES ACTIFS
        obstacles_solides = [spawn_floor_rect]
        if bleu_actif:
            obstacles_solides.extend(couleur_plat_actu["bleu"])
        else:
            obstacles_solides.extend(couleur_plat_actu["rouge"])
        if not(joyau_present):
            obstacles_solides.append(couleur_plat_actu["jaune"][0])

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if est_bouton_saut(event, controller):
                if joueur.tenter_saut(obstacles_solides):
                    bleu_actif = not bleu_actif
            elif est_bouton_pause(event, controller):
                fond_pause = screen.copy()
                etat = "pause"
                index_pause = 0
                dernier_mouv_menu = pygame.time.get_ticks()
                break

        # Si on vient d'ouvrir la pause, on sort du if jeu.
        if etat != "jeu":
            continue

        # Détection d'une collision avec la lave
        if joueur.rect.colliderect(lava_rect):
            joueur.rect.topleft = (50, 400)
            gravite = 0
            vitesse_x = 0
            if tableau_joyau[num_niveau] != 0 and len(joyau) == 0:
                j = Joyaux(tableau_joyau[num_niveau][0], tableau_joyau[num_niveau][1])
                j.cree_joyau()
                joyau.append(j)
                joyau_present = True

        # 2. LA DÉTECTION DE COLLISION ET LA PHYSIQUE DU JOUEUR
        joueur.mettre_a_jour_physique(obstacles_solides, niveau_actuelle, bleu_actif, lava_rect)
        joueur.appliquer_direction_input(lire_direction(controller), dt)

        # --- AFFICHAGE ---
        screen.blit(fond_img, (0, 0))
        screen.blit(sol_img, spawn_floor_rect.topleft)
        screen.blit(lave_img, lava_rect.topleft)

        couleur_plat_actu = {"rouge": [], "bleu": [], "jaune": []}
        for i in niveau_actuelle:
            i.affiche_plat(bleu_actif, screen, joyau_present)
            couleur_plat_actu[i.get_couleur()].append(i.get_plat())
        if joyau_present:
            if joyau[0].contact(joueur.rect):
                joyau.pop()
            else:
                joyau[0].affiche_joyau(screen)

        # --- ANIMATION ET AFFICHAGE DU JOUEUR ---

        joueur.animer(dt, obstacles_solides)
        joueur.afficher(screen)

        if AFFICHER_HITBOX:
            pygame.draw.rect(screen, (255, 0, 0), joueur.rect, 2)

        # Logique de victoire
        if joueur.rect.bottom == couleur_plat_actu["jaune"][0].top and joueur.rect.right > couleur_plat_actu["jaune"][0].left and joueur.rect.left < couleur_plat_actu["jaune"][0].right and not(joyau_present):
            victory(screen)
            pygame.display.update()
            pygame.time.delay(2000)

            if len(tableau_niveau) > num_niveau + 1:
                num_niveau += 1
                if not mode_admin and num_niveau > niveau_max_debloque:
                    niveau_max_debloque = num_niveau
                    sauvegarder_progression(niveau_max_debloque)
                init_niveau()
                clock.tick(60)
                dt = 0
            else:
                screen.blit(fond_img, (0, 0))
                screen.blit(sol_img, spawn_floor_rect.topleft)
                screen.blit(lave_img, lava_rect.topleft)
                for i in niveau_actuelle:
                    i.affiche_plat(bleu_actif, screen, joyau_present)
                joueur.afficher(screen)
                fin_jeu(screen)
                pygame.display.update()
                pygame.time.delay(5000)
                etat = "accueil"

        pygame.display.update()
        dt = clock.tick(60) / 1000