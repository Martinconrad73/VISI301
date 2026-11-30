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
    if tableau_joyau[num_niveau]!=0:
        j= Joyaux(tableau_joyau[num_niveau][0],tableau_joyau[num_niveau][1])
        j.cree_joyau()
        joyau.append(j)

    player_rect = image.get_rect(topleft=(50, 400)) #position initiale du joueur
    gravite = 0
    vitesse_x = 0
    couleur_plat_actu = {"rouge": [], "bleu": [], "jaune": []}
    for i in niveau_actuelle:
        i.cree_plat()
        couleur_plat_actu[i.get_couleur()].append(i.get_plat())
    bleu_actif = True

# Création des plateformes (x, y, largeur, hauteur)

def get_niveau(num_niv: int)-> list:
    tab = []
    for i in range(len(tableau_niveau[num_niv])):
        for j in range(len(tableau_niveau[num_niv][i])):
            plat = tableau_niveau[num_niv][i][j]
            if plat != 0:
                if plat[0] == "b":
                    tab.append(plateform(j*64, i*64, plat[1], 20, "bleu", plat[2],plat[3]))
                elif plat[0] == "r":
                    tab.append(plateform(j*64, i*64, plat[1], 20, "rouge", plat[2],plat[3]))
                elif plat[0] == "j":
                    tab.append(plateform(j*64, i*64, plat[1], 20, "jaune", plat[2],plat[3]))
    return tab

def collisions_verticales(gravite : float):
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

def secu(gravite : float):
    if player_rect.top > 576: # Si le joueur tombe en dehors de l'écran
        player_rect.topleft = (50, 400)
        gravite = 0
    return gravite # Il est nécessaire de retourner gravité car elle est modifiée dans la fonction.

def victory():
    font = pygame.font.Font(None, 74)
    text = font.render("Gagné !", True, (255, 255, 255))
    text_rect = text.get_rect(center=(512, 288))
    fond = pygame.Surface((1024, 576))
    fond.set_alpha(128)  # Transparence
    screen.blit(fond, (0, 0))
    screen.blit(text, text_rect)

def fin_jeu():
    font = pygame.font.Font(None, 74)
    text = font.render("Bravo vous avez fini le jeu !", True, (255, 255, 255))
    text_rect = text.get_rect(center=(512, 288))
    fond = pygame.Surface((1024, 576))
    fond.set_alpha(128)  # Transparence
    screen.blit(fond, (0, 0))
    screen.blit(text, text_rect)

# Initialisation de Pygame et création de la fenêtre

pygame.init()
pygame.joystick.init() #initialisation de la manette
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

saut=0
direct= 0
screen = pygame.display.set_mode(taille_originale, pygame.SCALED | pygame.RESIZABLE | pygame.FULLSCREEN)
clock = pygame.time.Clock()
dt = 0
image = pygame.transform.scale(pygame.image.load("img/immobile.png").convert_alpha(), (80, 80))

# Textures et fond

fond_img = pygame.transform.scale(pygame.image.load("img/fond.png").convert(), taille_originale)
sol_img = pygame.transform.scale(pygame.image.load("img/sol.png").convert_alpha(), (200, 50))
lave_img = pygame.transform.scale(pygame.image.load("img/lave.png").convert_alpha(), (824, 50))
tab_pos = {"0" : "img/immobile.png", "1": "img/droite.png", "2": "img/gauche.png", "10": "img/immobile.png", "11": "img/saut_d.png", "12": "img/saut_g.png"}

# Les rectangles du sol

spawn_floor_rect = pygame.Rect(0, 526, 200, 50)  
lava_rect = pygame.Rect(200, 526, 824, 50)
num_niveau=0
init_niveau() # On initialise le niveau 0

# État du jeu : True = Bleu solide, False = Rouge solide

bleu_actif = True 

gravite = 0
vitesse_x = 0

while True:
    joyau_present = len(joyau)>0
    # 1. DÉFINITION DES OBSTACLES ACTIFS

    # On crée une liste contenant le sol + la couleur actuellement active

    obstacles_solides = [spawn_floor_rect, couleur_plat_actu["jaune"][0]]
    if bleu_actif:
        obstacles_solides.extend(couleur_plat_actu["bleu"])
    else:
        obstacles_solides.extend(couleur_plat_actu["rouge"])

    for event in pygame.event.get(): 
        if event.type == pygame.QUIT:
            pygame.quit() 
            sys.exit()
        if controller is None :  # Touches Ordinateur
            if event.type == pygame.KEYDOWN: 
                # --- SAUT ---
                if event.key == pygame.K_SPACE:
                    saut=10
                    
                    # On vérifie si on touche un des obstacles solides

                    for obstacle in obstacles_solides:

                        # Si le joueur est aligné en Y et au-dessus en X

                        if player_rect.bottom <= obstacle.bottom and player_rect.bottom >= obstacle.top -10 and player_rect.right > obstacle.left and player_rect.left < obstacle.right:
                            gravite = -12
                            saut= 0
                            bleu_actif = not bleu_actif # Inverse l'état (True devient False, et inversement)
                            break # On arrête de chercher, on a trouvé le sol
                    
        else : #Touches Manette générique

            if event.type == pygame.JOYBUTTONDOWN:
                if event.button == bouton_A or  event.button == VISI_L2:
                    saut=10

                    # On vérifie si on touche un des obstacles solides

                    for obstacle in obstacles_solides:
                        
                    # Si le joueur est aligné en Y et au-dessus en X

                        if player_rect.bottom <= obstacle.bottom and player_rect.bottom >= obstacle.top -10 and player_rect.right > obstacle.left and player_rect.left < obstacle.right:
                            gravite = -12
                            bleu_actif = not bleu_actif # Inverse l'état (True devient False, et inversement)
                            saut = 0
                            break # On arrête de chercher, on a trouvé le sol

    # Détection d'une colision avec la lave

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
    if direction != None:
        if direction == "G":
            player_rect.x -= 1
        elif direction == "D":
            player_rect.x += 1
    
    # On vérifie les collisions verticales

    gravite = collisions_verticales(gravite) #Ici, on est obligé de récupérer la valeur de gravité, car sinon le joueur accumulerait la gravité et tomberait à travers les plateformes.

    # On vérifie les collisions horizontales
    
    player_rect.x += vitesse_x

    collisions_horizontales(vitesse_x) #Par contre ici, on ne récupère pas la valeur de vitesse_x, car on ne la modifie pas dans la fonction.

    # --- DÉTECTION DES TOUCHES ---

    if controller is None : 
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            direct=2
            vitesse_x = -300 * dt
        elif keys[pygame.K_RIGHT]:
            direct=1
            vitesse_x = 300 * dt
        else:
            direct=0
            vitesse_x = 0
    else :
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
    
    
    couleur_plat_actu ={"rouge" :[],"bleu": [], "jaune": []}
    for i in niveau_actuelle:
        i.affiche_plat(bleu_actif,screen,joyau_present)
        couleur_plat_actu[i.get_couleur()].append(i.get_plat())
    if joyau_present :
        if joyau[0].contact(player_rect):
            joyau.pop()
        else:
            joyau[0].affiche_joyau(screen)
    # On dessine le joueur

    gravite = secu(gravite) #Ici, on est obligé de récupérer la valeur de gravité, car sinon le joueur accumulerait la gravité et tomberait à travers les plateformes.
    image = pygame.transform.scale(pygame.image.load(tab_pos[str(direct+saut)]).convert_alpha(), (80, 80))
    screen.blit(image, player_rect)

    # Dessinn de la plateforme jaune (toujours pleine)

    # Logique de victoire

    if player_rect.bottom == couleur_plat_actu["jaune"][0].top and player_rect.right > couleur_plat_actu["jaune"][0].left and player_rect.left < couleur_plat_actu["jaune"][0].right and not(joyau_present):
        victory()
        pygame.display.update() 
        pygame.time.delay(2000) 
        
        if len(tableau_niveau) > num_niveau + 1:
            num_niveau += 1
            init_niveau()
            
        else:
            screen.blit(fond_img, (0, 0))
            screen.blit(sol_img, spawn_floor_rect.topleft)
            screen.blit(lave_img, lava_rect.topleft)
            for i in niveau_actuelle:
                i.affiche_plat(bleu_actif, screen,joyau_present)
            screen.blit(image, player_rect)
            fin_jeu()
            pygame.display.update() 
            pygame.time.delay(5000) 
            pygame.quit()
            sys.exit()
    
    pygame.display.update()
    dt = clock.tick(60) / 1000