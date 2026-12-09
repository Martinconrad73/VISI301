import pygame
class Joyaux :

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.image = pygame.transform.scale(pygame.image.load("img/img_decor/joyau.png").convert_alpha(), (30, 30))

    def cree_joyau(self) -> None:
         self.joyau = pygame.Rect(self.x, self.y, 30, 30)

    def get_xy_joyau(self) -> tuple:
        return (self.x,self.y)
    
    def affiche_joyau(self,ecran)-> None:
        ecran.blit(self.image, self.joyau)

    def enlever_joyau(self)-> None:
        self.joyau.kill()
    def contact(self,player)->bool:
        return player.colliderect(self.joyau)
    