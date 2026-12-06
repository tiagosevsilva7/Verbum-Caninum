import pygame


pygame.mixer.init()

musica_inicial = "assets/músicas/menu_inicial.mp3"

def musica_menu_inicial():
    pygame.mixer.music.load("assets/músicas/menu_inicial.mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)  

def musica_batalha():
    pygame.mixer.music.load("assets/músicas/musica_batalha.mp3")
    pygame.mixer.music.set_volume(0.07)
    pygame.mixer.music.play(-1)
