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
    return jogador, posicao, coletaveis, quantidades, 0, proxima_aparicao




def jogar():
    pygame.init()
    config.definir_volume(config.volume)
    tela = pygame.display.set_mode((largura, altura))
    pygame.display.set_caption("Verbum Caninum")
    relogio = pygame.time.Clock()
    fonte = pygame.font.Font(None, 24)
    menu = TelaMenu(largura, altura)
    opcoes = TelaOpcoes(largura, altura)
    estado = "menu"


    while estado != "sair":
        eventos = pygame.event.get()
        pos_mouse = pygame.mouse.get_pos()


        if any(evento.type == pygame.QUIT for evento in eventos):
            estado = "sair"
        elif estado == "menu":
            if any(evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE for evento in eventos):
                estado = "sair"
            else:
                estado = menu.processar_eventos(eventos, pos_mouse)
            if estado == "jogando":
                jogador, posicao, coletaveis, quantidades, placar, proxima_aparicao = comecar_partida()
            elif estado == "opcoes":
                opcoes.abrir()
        elif estado == "opcoes":
            estado = opcoes.processar_eventos(eventos, pos_mouse)
        elif estado == "jogando":
            for evento in eventos:
                if evento.type == pygame.KEYDOWN and estado == "jogando":
                    if evento.key == pygame.K_ESCAPE:
                        estado = "menu"
                    elif evento.key == pygame.K_r:
                        jogador, posicao, coletaveis, quantidades, placar, proxima_aparicao = comecar_partida()


        if estado == "menu":
            menu.desenhar(tela, pos_mouse)
        elif estado == "opcoes":
            opcoes.desenhar(tela, pos_mouse)
        elif estado == "jogando":
            teclas = pygame.key.get_pressed()
            dx = teclas[pygame.K_d] - teclas[pygame.K_a]
            dy = teclas[pygame.K_s] - teclas[pygame.K_w]
            mover(jogador, posicao, dx, dy)


            agora = pygame.time.get_ticks()
            if agora >= proxima_aparicao:
                ocupados = obstaculos + [jogador]
                ocupados.extend(coletavel for coletavel, _ in coletaveis)
                coletavel = posicionar_coletavel(ocupados)
                if coletavel is not None:
                    nome = random.choice(tuple(tipos_coletaveis))
                    coletaveis.append((coletavel, nome))
                proxima_aparicao = agora + intervalo_atual()


            restantes = []
            for coletavel, nome in coletaveis:
                if jogador.colliderect(coletavel):
                    quantidades[nome] += 1
                    placar += pontos_por_coletavel
                else:
                    restantes.append((coletavel, nome))
            coletaveis = restantes


            tela.fill((16, 19, 31))
            for obstaculo in obstaculos:
                pygame.draw.rect(tela, (78, 91, 117), obstaculo)
            for coletavel, nome in coletaveis:
                pygame.draw.circle(tela, tipos_coletaveis[nome], coletavel.center, 7)
            pygame.draw.rect(tela, (251, 83, 100), jogador)


            pygame.draw.rect(tela, (26, 32, 48), (0, 0, largura, arena.top))
            texto = fonte.render(f"Placar: {placar}", True, (234, 239, 251))
            tela.blit(texto, (14, 16))
            x = 108
            for nome, quantidade in quantidades.items():
                texto = fonte.render(f"{nome}: {quantidade}", True, tipos_coletaveis[nome])
                tela.blit(texto, (x, 16))
                x += texto.get_width() + 12
            controles = fonte.render("WASD: mover   |   R: reiniciar   |   ESC: menu", True, (190, 202, 221))
            tela.blit(controles, (largura - controles.get_width() - 14, 16))


        if estado != "sair":
            pygame.display.flip()
            relogio.tick(60)


    pygame.quit()




if __name__ == "__main__":
    jogar()