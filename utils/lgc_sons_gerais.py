import pygame

pygame.mixer.init()

# DEFININDO "ENDEREÇO" E VOLUME DE CADA SOM

som_botao_entrada = pygame.mixer.Sound("assets/sons/barulho_botao_entrada.mp3")
som_botao_entrada.set_volume(0.3)


som_botao_saida = pygame.mixer.Sound("assets/sons/som_botao_saida1.mp3")
som_botao_saida.set_volume(0.5)


som_do_turbo = pygame.mixer.Sound("assets/sons/som_turbo.ogg")
som_do_turbo.set_volume(0.1)


som_da_cura = pygame.mixer.Sound("assets/sons/som_vida1.mp3")
som_da_cura.set_volume(0.2)


som_do_pergaminho = pygame.mixer.Sound("assets/sons/som_pergaminho.mp3")
som_do_pergaminho.set_volume(0.5)


som_da_bala = pygame.mixer.Sound("assets/sons/som_bala.mp3")
som_da_bala.set_volume(0.05)


levou_dano_hp = pygame.mixer.Sound("assets/sons/perdeu_vida_som.ogg")
levou_dano_hp.set_volume(0.5)


def botao_barulho_entrada():
    som_botao_entrada.play()


def barulho_botao_saida():
    som_botao_saida.play()


# Definindo som de cada coletavel
def som_dos_coletaveis(nome):

    if nome == "Turbo":
        som_do_turbo.play()

    if nome == "Cura":
        som_da_cura.play()

    if nome == "Pergaminhos":
        som_do_pergaminho.play()

def som_tiro():
    som_da_bala.play()

def levou_dano():
    levou_dano_hp.play()


