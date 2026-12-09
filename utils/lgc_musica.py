import pygame

from configuracoes import config
from constantes import ASSETS


def tocar_musica(arquivo, volume):
    if pygame.mixer.get_init():
        pygame.mixer.music.load(ASSETS / "músicas" / arquivo)
        config.definir_volume_musica(volume)
        pygame.mixer.music.play(-1)


def musica_menu_inicial():
    tocar_musica("menu_inicial.mp3", 0.5)


def musica_batalha():
    tocar_musica("musica_batalha.mp3", 0.07)
