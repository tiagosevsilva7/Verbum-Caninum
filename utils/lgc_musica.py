import pygame
from configuracoes import config

musica_inicial = "assets/músicas/menu_inicial.mp3"
musica_da_batalha = "assets/músicas/musica_batalha.mp3"

def musica_menu_inicial():

    pygame.mixer.music.load(musica_inicial)
    config.definir_volume_musica(0.5)
    pygame.mixer.music.play(-1)

def musica_batalha():

    pygame.mixer.music.load(musica_da_batalha)
    config.definir_volume_musica(0.07)
    pygame.mixer.music.play(-1)