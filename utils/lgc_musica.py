import pygame


pygame.mixer.init()

def musica_menu_inicial():
    pygame.mixer.music.load("assets/músicas/menu_inicial.mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)  
