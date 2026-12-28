# Importation du module pygame pour la gestion des événements liés au joueur. config.py contient les constantes de configuration du jeu.

import pygame
from config import HITBOX_LARGEUR, HITBOX_HAUTEUR, DECALAGE_Y, VITESSE_ANIM, AFFICHER_HITBOX

# Classe représentant le joueur dans le jeu

class Joueur:
    def __init__(self):
        """Initialise le joueur avec ses propriétés et charge les images pour l'animation."""
        chemins_pos = {
            "0": ["img/img_joueur/immobiled.png", "img/img_joueur/immobileg.png"],
            "1": ["img/img_joueur/droite1.png", "img/img_joueur/immobiled.png", "img/img_joueur/droite2.png", "img/img_joueur/immobiled.png"],
            "2": ["img/img_joueur/gauche1.png", "img/img_joueur/immobileg.png", "img/img_joueur/gauche2.png", "img/img_joueur/immobileg.png"],
            "10": ["img/img_joueur/saut_d.png", "img/img_joueur/saut_g.png"],
            "11": ["img/img_joueur/saut_d.png"],
            "12": ["img/img_joueur/saut_g.png"]
        }
        self.tab_pos = {
            cle: [pygame.transform.scale(pygame.image.load(c).convert_alpha(), (56, 80)) for c in chemins]
            for cle, chemins in chemins_pos.items()
        }
        self.reinitialiser()

    def reinitialiser(self):
        """Remet le joueur à son état initial pour un début de niveau."""
        self.rect = pygame.Rect(50, 400, HITBOX_LARGEUR, HITBOX_HAUTEUR)
        self.gravite = 0
        self.vitesse_x = 0
        self.direct = 0
        self.saut = 0
        self.anim_timer = 0.0
        self.anim_index = 0
        self.dernier_cote = 0 # 0 = droite, 1 = gauche
        self.cle_precedente = "0"
        self.image = self.tab_pos["0"][0]

    def respawn(self):
        """Replace le joueur au point de départ (lave ou chute hors écran)."""
        self.rect.topleft = (50, 400)
        self.gravite = 0
        self.vitesse_x = 0

    def tenter_saut(self, obstacles_solides: list) -> bool:
        """Tente un saut. Retourne True si le saut a réussi (pour inverser bleu_actif)."""
        for obstacle in obstacles_solides:
            if (self.rect.bottom <= obstacle.bottom and self.rect.bottom >= obstacle.top - 10 and self.rect.right > obstacle.left and self.rect.left < obstacle.right):
                self.gravite = -12
                return True
        return False

    def appliquer_direction_input(self, dir_input: int, dt: float):
        """Applique la direction du joueur en fonction de l'entrée (gauche, droite ou immobile)."""
        if dir_input == -1:
            self.direct = 2
            self.vitesse_x = -300 * dt
        elif dir_input == 1:
            self.direct = 1
            self.vitesse_x = 300 * dt
        else:
            self.direct = 0
            self.vitesse_x = 0

    def suivre_plateforme(self, niveau_actuelle: list, bleu_actif: bool):
        """Fait suivre le joueur par les plateformes mobiles si elles sont en contact avec lui"""
        for obstacle in niveau_actuelle:
            if ((self.rect.colliderect(obstacle.get_plat()) and obstacle.get_couleur() == "rouge" and not bleu_actif)
                or (self.rect.colliderect(obstacle.get_plat()) and obstacle.get_couleur() == "bleu" and bleu_actif)):
                direction = obstacle.get_direction()
                vitesse = obstacle.get_vitesse()
                if direction == "G":
                    self.rect.x -= vitesse
                elif direction == "D":
                    self.rect.x += vitesse
                break

    def collisions_verticales(self, obstacles_solides: list):
        """Gère les collisions verticales du joueur avec les plateformes solides."""
        for obstacle in obstacles_solides:
            if self.rect.colliderect(obstacle):
                if self.gravite > 0:
                    self.rect.bottom = obstacle.top
                    self.gravite = 0
                elif self.gravite < 0:
                    self.rect.top = obstacle.bottom
                    self.gravite = 0

    def collisions_horizontales(self, obstacles_solides: list):
        """Gère les collisions horizontales du joueur avec les plateformes solides."""
        for obstacle in obstacles_solides:
            if self.rect.colliderect(obstacle):
                if self.vitesse_x > 0:
                    self.rect.right = obstacle.left
                elif self.vitesse_x < 0:
                    self.rect.left = obstacle.right

    def est_au_sol(self, obstacles_solides: list) -> bool:
        """Vérifie si le joueur est au sol (en contact avec une plateforme solide)."""
        pieds = self.rect.move(0, 2)
        for obstacle in obstacles_solides:
            if pieds.colliderect(obstacle) and self.rect.bottom <= obstacle.top + 2:
                return True
        return False

    def mettre_a_jour_physique(self, obstacles_solides: list, niveau_actuelle: list, bleu_actif: bool, lava_rect: pygame.Rect):
        """Met à jour la physique du joueur : gravité, collisions et suivi des plateformes."""
        if self.rect.colliderect(lava_rect):
            self.respawn()

        self.gravite += 0.5
        self.rect.y += self.gravite

        self.suivre_plateforme(niveau_actuelle, bleu_actif)
        self.collisions_verticales(obstacles_solides)

        self.rect.x += self.vitesse_x
        self.collisions_horizontales(obstacles_solides)

        if self.rect.top > 576:
            self.respawn()

    def animer(self, dt: float, obstacles_solides: list):
        """Gère l'animation du joueur en fonction de sa direction et de son état (immobile, en mouvement ou en saut)."""
        if self.direct == 1:
            self.dernier_cote = 0
        elif self.direct == 2:
            self.dernier_cote = 1

        self.saut = 0 if self.est_au_sol(obstacles_solides) else 10
        cle_anim = str(self.direct + self.saut)

        if cle_anim != self.cle_precedente:
            self.anim_index = 0
            self.anim_timer = 0.0
            self.cle_precedente = cle_anim

        if cle_anim in ("0", "10"):
            self.image = self.tab_pos[cle_anim][self.dernier_cote]
        elif len(self.tab_pos[cle_anim]) > 1:
            self.anim_timer += dt
            if self.anim_timer >= VITESSE_ANIM:
                self.anim_timer = 0.0
                self.anim_index = (self.anim_index + 1) % len(self.tab_pos[cle_anim])
            self.image = self.tab_pos[cle_anim][self.anim_index]
        else:
            self.image = self.tab_pos[cle_anim][0]

    def afficher(self, screen):
        """Affiche le joueur à l'écran avec son image actuelle et sa hitbox si activée."""
        sprite_rect = self.image.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + DECALAGE_Y))
        screen.blit(self.image, sprite_rect)
        if AFFICHER_HITBOX:
            pygame.draw.rect(screen, (255, 0, 0), self.rect, 2)