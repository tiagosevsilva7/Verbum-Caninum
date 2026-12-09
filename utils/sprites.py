import pygame

from constantes import ASSETS


def carregar_quadros(arquivo, quantidade, tamanho):
    folha = pygame.image.load(ASSETS / "imagens" / arquivo).convert_alpha()
    largura, altura = folha.get_size()
    quadros = []
    for indice in range(quantidade):
        esquerda = indice * largura // quantidade
        direita = (indice + 1) * largura // quantidade
        quadro = folha.subsurface((esquerda, 0, direita - esquerda, altura))
        quadro = quadro.subsurface(quadro.get_bounding_rect(min_alpha=24))
        escala = tamanho / max(quadro.get_size())
        dimensoes = (round(quadro.get_width() * escala), round(quadro.get_height() * escala))
        quadros.append(pygame.transform.smoothscale(quadro, dimensoes))
    return quadros
