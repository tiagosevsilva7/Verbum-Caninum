import random

import pygame
from interface.menu import TelaMenu
from interface.opcoes import TelaOpcoes
from configuracoes import config

largura = 1280
altura = 720
velocidade = 4
pontos_por_coletavel = 25
intervalo_coletaveis_ms = 3000
intervalo_teste_ms = 500

arena = pygame.Rect(0, 50, largura, altura - 50)

obstaculos = [
    pygame.Rect(144, 148, 88, 30),
    pygame.Rect(425, 245, 36, 88),
    pygame.Rect(185, 365, 102, 30),
]

tipos_coletaveis = {
    'Azul': (90, 172, 255),
    'Vermelho': (255, 80, 96),
    'Branco': (245, 245, 245),
}


def intervalo_atual():
    return config.tempo_espera(intervalo_coletaveis_ms, intervalo_teste_ms)


def mover(jogador, posicao, dx, dy):
    direcao = pygame.Vector2(dx, dy)
    if direcao.length_squared() != 0:
        direcao.scale_to_length(velocidade)

    x_anterior = jogador.x
    novo_x = max(arena.left, min(posicao.x + direcao.x, arena.right - jogador.width))
    jogador.x = round(novo_x)
    if jogador.collidelist(obstaculos) == -1:
        posicao.x = novo_x
    else:
        jogador.x = x_anterior

    y_anterior = jogador.y
    novo_y = max(arena.top, min(posicao.y + direcao.y, arena.bottom - jogador.height))
    jogador.y = round(novo_y)
    if jogador.collidelist(obstaculos) == -1:
        posicao.y = novo_y
    else:
        jogador.y = y_anterior


def posicionar_coletavel(ocupados):
    coletavel = pygame.Rect(0, 0, 14, 14)
    limite_x = arena.right - coletavel.width
    limite_y = arena.bottom - coletavel.height

    for tentativa in range(100):
        coletavel.x = random.randint(arena.left, limite_x)
        coletavel.y = random.randint(arena.top, limite_y)
        if coletavel.collidelist(ocupados) == -1:
            return coletavel

    ocupados_ordenados = sorted(ocupados, key=lambda ocupado: ocupado.left)
    for topo in range(arena.top, limite_y + 1):
        esquerda = arena.left
        for ocupado in ocupados_ordenados:
            if ocupado.left >= esquerda + coletavel.width:
                break
            if ocupado.top < topo + coletavel.height and ocupado.bottom > topo:
                esquerda = max(esquerda, ocupado.right)
                if esquerda > limite_x:
                    break
        if esquerda <= limite_x:
            coletavel.topleft = (esquerda, topo)
            return coletavel

    return None


def comecar_partida():
    jogador = pygame.Rect(0, 0, 20, 20)
    jogador.center = arena.center
    posicao = pygame.Vector2(jogador.topleft)
    coletaveis = []
    proxima_aparicao = pygame.time.get_ticks() + intervalo_atual()
    quantidades = dict.fromkeys(tipos_coletaveis, 0)
    return jogador, posicao, coletaveis, quantidades, 0, proxima_aparicao, {}


def jogar():
    pygame.init()
    config.definir_volume(config.volume)
if __name__ == "__main__":
    jogar()