import pygame, sys, time
from Plateforme import plateform
from joyaux import Joyaux
from niveau import tableau_niveau, tableau_joyau
taille_originale = (1024, 576)

# Commentaires et recommandations pour la suite du projet : 
# - Bonne chose qu'on ait un proto fonctionnel, il faut continuer sur cette voie.
# - possible de réfléchir à des mécaniques supplémentaires, de type double jump, dash, 3 couleurs au lieu de 2, etc...
# - implémentation des niveaux à améliorer pour simplifier le fonctionnement (une grille de type mat ou txt qui prenne 
# diverses lettres qui indiquent que ce sont le sol, les plateformes, etc... (On peut en parler avec Baptiste, Simon
# et Killian qui ont un jeu type Binding of Isaac qui fonctionne sur une grille. aucun risque de mouvement d'ailleurs, 
# le perso en est complètement détaché, de même que le reste.))
# - Le code de la manette visi est dispo sur le wiki, il faut qu'on bosse dessus pour l'implémenter

# Initialisation
def init_niveau():
    global niveau_actuelle, couleur_plat_actu, player_rect, gravite, vitesse_x, bleu_actif, image, joyau
    niveau_actuelle = get_niveau(num_niveau)
    joyau = []
    if tableau_joyau[num_niveau] != 0:
        j = Joyaux(tableau_joyau[num_niveau][0], tableau_joyau[num_niveau][1])
        j.cree_joyau()
        joyau.append(j)

    player_rect = image.get_rect(topleft=(50, 400)) # position initiale du joueur
    gravite = 0
    vitesse_x = 0
    couleur_plat_actu = {"rouge": [], "bleu": [], "jaune": []}
    for i in niveau_actuelle:
        i.cree_plat()
        couleur_plat_actu[i.get_couleur()].append(i.get_plat())
    bleu_actif = True

# Création des plateformes (x, y, largeur, hauteur)

def get_niveau(num_niv: int) -> list:
    tab = []
    for i in range(len(tableau_niveau[num_niv])):
        for j in range(len(tableau_niveau[num_niv][i])):
            plat = tableau_niveau[num_niv][i][j]
            if plat != 0:
                if plat[0] == "b":
                    tab.append(plateform(j*64, i*64, plat[1], 20, "bleu", plat[2], plat[3]))
                elif plat[0] == "r":
                    tab.append(plateform(j*64, i*64, plat[1], 20, "rouge", plat[2], plat[3]))
                elif plat[0] == "j":
                    tab.append(plateform(j*64, i*64, plat[1], 20, "jaune", plat[2], plat[3]))
    return tab

def collisions_verticales(gravite: float):
    for obstacle in obstacles_solides:
        if player_rect.colliderect(obstacle):
            # Si le joueur tombe (mouvement vers le bas)
            if gravite > 0: 
                player_rect.bottom = obstacle.top
                gravite = 0 # Stoppe la chute pour le faire rester sur la plateforme
                
            # Si le joueur saute et tape sa tête (mouvement vers le haut)
            elif gravite < 0: 
                player_rect.top = obstacle.bottom
                gravite = 0 # Stoppe l'ascension pour le faire retomber
    return gravite # Il est nécessaire de retourner gravité car elle est modifiée dans la fonction.

def collisions_horizontales(vitesse_x: float):
    for obstacle in obstacles_solides: 
        if player_rect.colliderect(obstacle):
            # Si on va vers la droite, on tape le mur par la gauche de l'obstacle
            if vitesse_x > 0:
                player_rect.right = obstacle.left
            
            # Si on va vers la gauche, on tape le mur par la droite de l'obstacle
            elif vitesse_x < 0:
                player_rect.left = obstacle.right # Il n'est pas nécessaire de retourner vitesse_x, car on ne la modifie pas.

def direction_plat():
    for obstacle in niveau_actuelle:
        if player_rect.colliderect(obstacle.get_plat()):
            return obstacle.get_direction() # On retourne la direction de la plateforme avec laquelle on a eu une collision
    return # Si aucune collision n'est détectée, on retourne rien pour indiquer qu'il n'y a pas de direction de plateforme active.

def gestion_dir(direction: str, player_rect: pygame.Rect):
    if direction == "G":
        player_rect.x -= 1
    elif direction == "D":
        player_rect.x += 1
    return player_rect # On retourne le rectangle du joueur modifié pour refléter le mouvement de la plateforme.

def secu(gravite: float):
    if player_rect.top > 576: # Si le joueur tombe en dehors de l'écran
        player_rect.topleft = (50, 400)
        gravite = 0
    return gravite # Il est nécessaire de retourner gravité car elle est modifiée dans la fonction.

# --- FONCTIONS D'AFFICHAGE DES MENUS ---

def afficher_fond_menu(titre: str, fond_surface=None):
    font1 = pygame.font.Font(None, 74)
    text = font1.render(titre, True, (255, 255, 255))
    text_rect = text.get_rect(center=(512, 120))
    voile = pygame.Surface((1024, 576))
    voile.set_alpha(140) # Transparence
    
    # Si on fournit un fond (ex: capture du jeu en pause), on l'affiche, sinon on met le fond classique
    screen.blit(fond_surface if fond_surface is not None else fond_img, (0, 0))
    screen.blit(voile, (0, 0))
    screen.blit(text, text_rect)

def dessiner_bouton(texte: str, rect: pygame.Rect, est_selectionne: bool):
    font = pygame.font.Font(None, 50)
    couleur_fond = (70, 70, 70) if est_selectionne else (25, 25, 25)
    pygame.draw.rect(screen, couleur_fond, rect, border_radius=8)
    
    # Bordure blanche pour bien voir le bouton sélectionné (utile à la manette/clavier)
    if est_selectionne:
        pygame.draw.rect(screen, (255, 255, 255), rect, width=3, border_radius=8)
        
    text_surf = font.render(texte, True, (255, 255, 255))
    text_rect = text_surf.get_rect(center=rect.center)
    screen.blit(text_surf, text_rect)

def lire_navigation_joystick(dernier_mouv: int, delai: int = 220):
    """Retourne -1 (précédent), +1 (suivant) ou 0 selon le joystick, avec un délai anti-rebond."""
    if controller is None or controller.get_numaxes() < 2:
        return 0, dernier_mouv
    
    maintenant = pygame.time.get_ticks()
    if maintenant - dernier_mouv < delai:
        return 0, dernier_mouv

    axe_0 = controller.get_axis(0)
    axe_1 = controller.get_axis(1)
    seuil = 0.6

    # On vérifie les deux axes pour que ça fonctionne autant sur Xbox que sur Visi 301
    if axe_0 < -seuil or axe_1 < -seuil:
        return -1, maintenant
    elif axe_0 > seuil or axe_1 > seuil:
        return 1, maintenant

    return 0, dernier_mouv

def victory():
    font = pygame.font.Font(None, 74)
    text = font.render("Gagné !", True, (255, 255, 255))
    text_rect = text.get_rect(center=(512, 288))
    fond = pygame.Surface((1024, 576))
    fond.set_alpha(128) # Transparence
    screen.blit(fond, (0, 0))
    screen.blit(text, text_rect)

def fin_jeu():
    font = pygame.font.Font(None, 74)
    text = font.render("Bravo vous avez fini le jeu !", True, (255, 255, 255))
    text_rect = text.get_rect(center=(512, 288))
    fond = pygame.Surface((1024, 576))
    fond.set_alpha(128) # Transparence
    screen.blit(fond, (0, 0))
    screen.blit(text, text_rect)

# Initialisation de Pygame et création de la fenêtre

pygame.init()
pygame.joystick.init() # initialisation de la manette
controller = None
if pygame.joystick.get_count() > 0:
    controller = pygame.joystick.Joystick(0)
    controller.init()

# --- Constantes Xbox (pour test) ---

bouton_X = 2  # Sur Visi 301, c'est K3
bouton_A = 0  # Sur Visi 301, c'est K1
bouton_B = 1  # Sur Visi 301, c'est K2
bouton_Y = 3  # Sur Visi 301, c'est K4

# --- Constantes Visi 301 ---

VISI_L2 = 4
VISI_R2 = 5
VISI_L1 = 6
VISI_R1 = 7
VISI_SELECT = 8
VISI_START = 9

# Définition des variables du jeu

saut = 0
direct = 0
screen = pygame.display.set_mode(taille_originale, pygame.SCALED | pygame.RESIZABLE | pygame.FULLSCREEN)
clock = pygame.time.Clock()
dt = 0
image = pygame.transform.scale(pygame.image.load("img/immobile.png").convert_alpha(), (80, 80))

# Textures et fond

fond_img = pygame.transform.scale(pygame.image.load("img/fond.png").convert(), taille_originale)
sol_img = pygame.transform.scale(pygame.image.load("img/sol.png").convert_alpha(), (200, 50))
lave_img = pygame.transform.scale(pygame.image.load("img/lave.png").convert_alpha(), (824, 50))
tab_pos = {"0": "img/immobile.png", "1": "img/droite.png", "2": "img/gauche.png", "10": "img/immobile.png", "11": "img/saut_d.png", "12": "img/saut_g.png"}

# Les rectangles du sol

spawn_floor_rect = pygame.Rect(0, 526, 200, 50)  
lava_rect = pygame.Rect(200, 526, 824, 50)
num_niveau = 0
init_niveau() # On initialise le niveau 0

# État du jeu : True = Bleu solide, False = Rouge solide

bleu_actif = True 
gravite = 0
vitesse_x = 0

# --- CONFIGURATION DES BOUTONS DES MENUS ---

# Menu d'accueil : liste de tuples (texte, rect, action)
boutons_accueil = [
    ("Niveaux", pygame.Rect(412, 300, 200, 55), "niveaux"),
    ("Quitter", pygame.Rect(412, 390, 200, 55), "quitter")
]

# Menu des niveaux : généré automatiquement selon len(tableau_niveau)
boutons_niveaux = []
for i in range(len(tableau_niveau)):
    col = i % 4
    ligne = i // 4
    x = 162 + col * 180
    y = 200 + ligne * 90
    boutons_niveaux.append((f"Niv {i + 1}", pygame.Rect(x, y, 150, 60), i))

# On ajoute le bouton Retour à la fin de la liste pour pouvoir y naviguer au clavier/manette
boutons_niveaux.append(("Retour", pygame.Rect(412, 480, 200, 55), "retour"))

# Menu in-game (Pause)
boutons_pause = [
    ("Reprendre", pygame.Rect(387, 230, 250, 55), "reprendre"),
    ("Niveaux", pygame.Rect(387, 315, 250, 55), "niveaux"),
    ("Accueil", pygame.Rect(387, 400, 250, 55), "accueil")
]

# Variables d'état et de navigation
etat = "accueil"       # Peut valoir "accueil", "niveaux", "jeu" ou "pause"
index_accueil = 0
index_niveaux = 0
index_pause = 0
dernier_mouv_menu = 0
fond_pause = None

# ================= BOUCLE PRINCIPALE =================

while True:

    # =====================================================
    # 1. MENU D'ACCUEIL
    # =====================================================
    if etat == "accueil":
        afficher_fond_menu("Bienvenue dans le jeu !")

        mouv_joy, dernier_mouv_menu = lire_navigation_joystick(dernier_mouv_menu)
        if mouv_joy != 0:
            index_accueil = (index_accueil + mouv_joy) % len(boutons_accueil)

        valider = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEMOTION:
                for i, (_, rect, _) in enumerate(boutons_accueil):
                    if rect.collidepoint(event.pos):
                        index_accueil = i
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, (_, rect, _) in enumerate(boutons_accueil):
                    if rect.collidepoint(event.pos):
                        index_accueil = i
                        valider = True
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_LEFT):
                    index_accueil = (index_accueil - 1) % len(boutons_accueil)
                elif event.key in (pygame.K_DOWN, pygame.K_RIGHT):
                    index_accueil = (index_accueil + 1) % len(boutons_accueil)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    valider = True
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            elif event.type == pygame.JOYHATMOTION:
                hat_x, hat_y = event.value
                if hat_y == 1 or hat_x == -1:
                    index_accueil = (index_accueil - 1) % len(boutons_accueil)
                elif hat_y == -1 or hat_x == 1:
                    index_accueil = (index_accueil + 1) % len(boutons_accueil)
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button in (bouton_A, VISI_START):
                    valider = True

        for i, (texte, rect, _) in enumerate(boutons_accueil):
            dessiner_bouton(texte, rect, i == index_accueil)

        if valider:
            action = boutons_accueil[index_accueil][2]
            if action == "niveaux":
                etat = "niveaux"
                index_niveaux = 0
                dernier_mouv_menu = pygame.time.get_ticks()
            elif action == "quitter":
                pygame.quit()
                sys.exit()

        pygame.display.update()
        clock.tick(30)

    # =====================================================
    # 2. MENU DE SÉLECTION DES NIVEAUX
    # =====================================================
    elif etat == "niveaux":
        afficher_fond_menu("Sélection du niveau")

        mouv_joy, dernier_mouv_menu = lire_navigation_joystick(dernier_mouv_menu)
        if mouv_joy != 0:
            index_niveaux = (index_niveaux + mouv_joy) % len(boutons_niveaux)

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
                if event.key in (pygame.K_LEFT, pygame.K_UP):
                    index_niveaux = (index_niveaux - 1) % len(boutons_niveaux)
                elif event.key in (pygame.K_RIGHT, pygame.K_DOWN):
                    index_niveaux = (index_niveaux + 1) % len(boutons_niveaux)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    valider = True
                elif event.key == pygame.K_ESCAPE:
                    retour = True
            elif event.type == pygame.JOYHATMOTION:
                hat_x, hat_y = event.value
                if hat_x == -1 or hat_y == 1:
                    index_niveaux = (index_niveaux - 1) % len(boutons_niveaux)
                elif hat_x == 1 or hat_y == -1:
                    index_niveaux = (index_niveaux + 1) % len(boutons_niveaux)
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button in (bouton_A, VISI_START):
                    valider = True
                elif event.button in (bouton_B, VISI_SELECT):
                    retour = True

        for i, (texte, rect, _) in enumerate(boutons_niveaux):
            dessiner_bouton(texte, rect, i == index_niveaux)

        if retour:
            etat = "accueil"
            dernier_mouv_menu = pygame.time.get_ticks()
        elif valider:
            action = boutons_niveaux[index_niveaux][2]
            if action == "retour":
                etat = "accueil"
                dernier_mouv_menu = pygame.time.get_ticks()
            else:
                num_niveau = action
                init_niveau()
                etat = "jeu"
                clock.tick(60) # Réinitialise le chronomètre pour éviter un saut de dt
                dt = 0

        pygame.display.update()
        clock.tick(30)

    # =====================================================
    # 3. MENU IN-GAME (PAUSE)
    # =====================================================
    elif etat == "pause":
        afficher_fond_menu("Pause", fond_pause)

        mouv_joy, dernier_mouv_menu = lire_navigation_joystick(dernier_mouv_menu)
        if mouv_joy != 0:
            index_pause = (index_pause + mouv_joy) % len(boutons_pause)

        valider = False
        reprendre_direct = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEMOTION:
                for i, (_, rect, _) in enumerate(boutons_pause):
                    if rect.collidepoint(event.pos):
                        index_pause = i
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, (_, rect, _) in enumerate(boutons_pause):
                    if rect.collidepoint(event.pos):
                        index_pause = i
                        valider = True
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_LEFT):
                    index_pause = (index_pause - 1) % len(boutons_pause)
                elif event.key in (pygame.K_DOWN, pygame.K_RIGHT):
                    index_pause = (index_pause + 1) % len(boutons_pause)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    valider = True
                elif event.key == pygame.K_ESCAPE:
                    reprendre_direct = True
            elif event.type == pygame.JOYHATMOTION:
                hat_x, hat_y = event.value
                if hat_y == 1 or hat_x == -1:
                    index_pause = (index_pause - 1) % len(boutons_pause)
                elif hat_y == -1 or hat_x == 1:
                    index_pause = (index_pause + 1) % len(boutons_pause)
            elif event.type == pygame.JOYBUTTONDOWN:
                if event.button == bouton_A:
                    valider = True
                elif event.button in (bouton_B, VISI_START, VISI_SELECT):
                    reprendre_direct = True

        for i, (texte, rect, _) in enumerate(boutons_pause):
            dessiner_bouton(texte, rect, i == index_pause)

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
    # 4. BOUCLE DE JEU
    # =====================================================
    elif etat == "jeu":
        joyau_present = len(joyau) > 0
        # 1. DÉFINITION DES OBSTACLES ACTIFS

        # On crée une liste contenant le sol + la couleur actuellement active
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

            # Ouverture du menu pause au clavier (fonctionne même si une manette est branchée)
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                fond_pause = screen.copy()
                etat = "pause"
                index_pause = 0
                dernier_mouv_menu = pygame.time.get_ticks()
                break

            if controller is None: # Touches Ordinateur
                if event.type == pygame.KEYDOWN:
                    # --- SAUT ---
                    if event.key == pygame.K_SPACE:
                        saut = 10
                        
                        # On vérifie si on touche un des obstacles solides
                        for obstacle in obstacles_solides:
                            # Si le joueur est aligné en Y et au-dessus en X
                            if player_rect.bottom <= obstacle.bottom and player_rect.bottom >= obstacle.top - 10 and player_rect.right > obstacle.left and player_rect.left < obstacle.right:
                                gravite = -12
                                saut = 0
                                bleu_actif = not bleu_actif # Inverse l'état (True devient False, et inversement)
                                break # On arrête de chercher, on a trouvé le sol
                        
            else: # Touches Manette générique
                if event.type == pygame.JOYBUTTONDOWN:
                    # Ouverture du menu pause à la manette
                    if event.button in (VISI_START, VISI_SELECT):
                        fond_pause = screen.copy()
                        etat = "pause"
                        index_pause = 0
                        dernier_mouv_menu = pygame.time.get_ticks()
                        break
                    elif event.button == bouton_A or event.button == VISI_L2:
                        saut = 10

                        # On vérifie si on touche un des obstacles solides
                        for obstacle in obstacles_solides:
                            # Si le joueur est aligné en Y et au-dessus en X
                            if player_rect.bottom <= obstacle.bottom and player_rect.bottom >= obstacle.top - 10 and player_rect.right > obstacle.left and player_rect.left < obstacle.right:
                                gravite = -12
                                bleu_actif = not bleu_actif # Inverse l'état (True devient False, et inversement)
                                saut = 0
                                break # On arrête de chercher, on a trouvé le sol

        # Si on vient d'ouvrir la pause, on saute le reste de la frame de jeu
        if etat != "jeu":
            continue

        # Détection d'une collision avec la lave
        if player_rect.colliderect(lava_rect):
            player_rect.topleft = (50, 400)
            gravite = 0
            vitesse_x = 0

        # --- LOGIQUE DE MOUVEMENT ---
        gravite += 0.5 
        player_rect.y += gravite

        # 2. LA DÉTECTION DE COLLISION (sur la liste des obstacles)

        # Tests de direction des plateformes (pour faire suivre le mouvement au joueur)
        direction = direction_plat()
        player_rect = gestion_dir(direction, player_rect) # On gère le mouvement du joueur en fonction de la direction de la plateforme sur laquelle il se trouve.
        
        # On vérifie les collisions verticales
        gravite = collisions_verticales(gravite) # Ici, on est obligé de récupérer la valeur de gravité, car sinon le joueur accumulerait la gravité et tomberait à travers les plateformes.

        # On vérifie les collisions horizontales
        player_rect.x += vitesse_x
        collisions_horizontales(vitesse_x) # Par contre ici, on ne récupère pas la valeur de vitesse_x, car on ne la modifie pas dans la fonction.

        # --- DÉTECTION DES TOUCHES ---
        if controller is None: 
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                direct = 2
                vitesse_x = -300 * dt
            elif keys[pygame.K_RIGHT]:
                direct = 1
                vitesse_x = 300 * dt
            else:
                direct = 0
                vitesse_x = 0
        else:
            mouvement_detecte = False
            
            # 1. Vérifier la croix directionnelle (Xbox de tests)
            if controller.get_numhats() > 0:
                hat_x, hat_y = controller.get_hat(0)
                if hat_x == -1:
                    vitesse_x = -300 * dt
                    direct = 2
                    mouvement_detecte = True
                elif hat_x == 1:
                    vitesse_x = 300 * dt
                    direct = 1
                    mouvement_detecte = True
                    
            # 2. Vérifier les joysticks pour la Visi 301
            if not mouvement_detecte and controller.get_numaxes() > 1:
                tolerence = 0.5 
                
                # Axe 0 = Joystick X standard Xbox (tests)
                # Axe 1 = Joystick Gauche/Droite de la Visi 301
                axe_0 = controller.get_axis(0)
                axe_1 = controller.get_axis(1)
                if axe_1 < -tolerence or axe_0 < -tolerence:
                    vitesse_x = -300 * dt
                    direct = 2
                elif axe_1 > tolerence or axe_0 > tolerence:
                    vitesse_x = 300 * dt
                    direct = 1
                else:
                    vitesse_x = 0
                    direct = 0
                    
            elif not mouvement_detecte:
                vitesse_x = 0
                direct = 0       
        
        # --- AFFICHAGE ---
        screen.blit(fond_img, (0, 0))
        screen.blit(sol_img, spawn_floor_rect.topleft)
        screen.blit(lave_img, lava_rect.topleft)
        
        couleur_plat_actu = {"rouge": [], "bleu": [], "jaune": []}
        for i in niveau_actuelle:
            i.affiche_plat(bleu_actif, screen, joyau_present)
            couleur_plat_actu[i.get_couleur()].append(i.get_plat())
        if joyau_present:
            if joyau[0].contact(player_rect):
                joyau.pop()
            else:
                joyau[0].affiche_joyau(screen)
                
        # On dessine le joueur
        gravite = secu(gravite) # Ici, on est obligé de récupérer la valeur de gravité, car sinon le joueur accumulerait la gravité et tomberait à travers les plateformes.
        image = pygame.transform.scale(pygame.image.load(tab_pos[str(direct+saut)]).convert_alpha(), (80, 80))
        screen.blit(image, player_rect)

        # Logique de victoire
        if player_rect.bottom == couleur_plat_actu["jaune"][0].top and player_rect.right > couleur_plat_actu["jaune"][0].left and player_rect.left < couleur_plat_actu["jaune"][0].right and not(joyau_present):
            victory()
            pygame.display.update() 
            pygame.time.delay(2000) 
            
            if len(tableau_niveau) > num_niveau + 1:
                num_niveau += 1
                init_niveau()
                clock.tick(60)
                dt = 0
            else:
                screen.blit(fond_img, (0, 0))
                screen.blit(sol_img, spawn_floor_rect.topleft)
                screen.blit(lave_img, lava_rect.topleft)
                for i in niveau_actuelle:
                    i.affiche_plat(bleu_actif, screen, joyau_present)
                screen.blit(image, player_rect)
                fin_jeu()
                pygame.display.update() 
                pygame.time.delay(5000) 
                etat = "accueil"
        
        pygame.display.update()
        dt = clock.tick(60) / 1000