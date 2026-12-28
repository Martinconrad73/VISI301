# Importation du module pygame pour la gestion des événements liés au Joyau.

import pygame

# Classe représentant un joyau dans le jeu

class Joyaux :
    def __init__(self, x: int, y: int) -> None:
        """Initialise un joyau à la position (x, y) avec une image de 30x30 pixels."""
        self.x = x
        self.y = y
        self.image = pygame.transform.scale(pygame.image.load("img/img_decor/joyau.png").convert_alpha(), (30, 30))

    def cree_joyau(self) -> None:
         """Crée le rectangle représentant le joyau à sa position actuelle."""
         self.joyau = pygame.Rect(self.x, self.y, 30, 30)

    def get_xy_joyau(self) -> tuple:
        """Retourne les coordonnées (x, y) du joyau."""
        return (self.x,self.y)
    
    def affiche_joyau(self,ecran)-> None:
        """Affiche le joyau à l'écran."""
        ecran.blit(self.image, self.joyau)

    def enlever_joyau(self)-> None:
        """Supprime le joyau de l'écran."""
        self.joyau.kill()
    
    def contact(self,player)->bool:
        """Vérifie si le joueur est en contact avec le joyau."""
        return player.colliderect(self.joyau)
    