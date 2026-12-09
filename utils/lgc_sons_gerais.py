import pygame

from configuracoes import config
from constantes import ASSETS

sons = {}


def carregar_sons():
    if not pygame.mixer.get_init():
        return
    arquivos = {
        "entrada": ("assets/sons/barulho_botao_entrada (1).mp3", 0.3),
        "saida": ("assets/sons/som_botao_saida1 (1).mp3", 0.5),
        "Turbo": ("assets/sons/som_turbo (1).ogg", 0.1),
        "Cura": ("assets/sons/som_vida1 (1).mp3", 0.2),
        "Pergaminhos": ("assets/sons/som_pergaminho (1).mp3", 0.5),
        "tiro": ("assets/sons/som_bala (1).mp3", 0.05),
        "dano": ("assets/sons/perdeu_vida_som (1).ogg", 0.5),
    }
    sons.clear()
    config.sons.clear()
    for nome, (arquivo, volume) in arquivos.items():
        sons[nome] = config.carregar_som(ASSETS / "sons" / arquivo, volume)


def tocar(nome):
    if pygame.mixer.get_init() and nome in sons:
        sons[nome].play()


def botao_barulho_entrada():
    tocar("entrada")


def barulho_botao_saida():
    tocar("saida")


def som_dos_coletaveis(nome):
    tocar(nome)


def som_tiro():
    tocar("tiro")


def levou_dano():
    tocar("dano")
