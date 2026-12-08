import random
from pathlib import Path

# Connfigurações gerais para os sons
from utils import lgc_musica
from utils import lgc_sons_gerais

import pygame
from interface.hud import ALTURA_FAIXA, HUD
from interface.menu import TelaMenu
from interface.opcoes import TelaOpcoes
from interface.tela import TelaJogo
from configuracoes import config


largura = 1920
altura = 1080
velocidade = 6
tamanho_jogador = 30
raio_coletavel = 11
pontos_por_coletavel = 25
intervalo_coletaveis_ms = 3000
intervalo_teste_ms = 500


arena = pygame.Rect(0, ALTURA_FAIXA, largura, altura - ALTURA_FAIXA)


obstaculos = [
    pygame.Rect(x, y + arena.top, w, h)
    for x, y, w, h in ((337, 273, 251, 81), (1392, 320, 79, 233), (604, 665, 268, 89))
]

# Contorno do piso em pixels do PNG, medidos a partir do canto superior esquerdo do mapa.
contorno_piso = [
    (283, 103), (1603, 103), (1692, 197), (1708, 292), (1740, 343),
    (1700, 387), (1697, 476), (1697, 582), (1707, 600), (1682, 670),
    (1682, 809), (1619, 850), (1484, 857), (1409, 908), (543, 908),
    (476, 876), (414, 846), (301, 839), (263, 779), (158, 730),
    (158, 603), (153, 512), (157, 395), (197, 349), (199, 265),
    (246, 243), (276, 172),
]


tipos_coletaveis = {
    'Pergaminhos': (90, 172, 255),
    'Turbo': (255, 80, 96),
    'Cura': (245, 245, 245),
}




def intervalo_atual():
    return config.tempo_espera(intervalo_coletaveis_ms, intervalo_teste_ms)


def medir_faixas_piso():
    piso = pygame.Surface(arena.size, pygame.SRCALPHA)
    pygame.draw.polygon(piso, (255, 255, 255), contorno_piso)
    esquerdas = [arena.right] * arena.height
    direitas = [arena.left] * arena.height
    for x, y in pygame.mask.from_surface(piso).outline():
        esquerdas[y] = min(esquerdas[y], x)
        direitas[y] = max(direitas[y], x + 1)
    return esquerdas, direitas


esquerdas_piso, direitas_piso = medir_faixas_piso()


def faixa_piso(retangulo):
    inicio = retangulo.top - arena.top
    fim = inicio + retangulo.height
    esquerda = max(esquerdas_piso[inicio:fim])
    direita = min(direitas_piso[inicio:fim]) - retangulo.width
    return esquerda, direita


def dentro_do_piso(retangulo):
    esquerda, direita = faixa_piso(retangulo)
    return esquerda <= retangulo.left <= direita


def mover(jogador, posicao, dx, dy):
    direcao = pygame.Vector2(dx, dy)
    if direcao.length_squared() != 0:
        direcao.scale_to_length(velocidade)


    x_anterior = jogador.x
    novo_x = max(arena.left, min(posicao.x + direcao.x, arena.right - jogador.width))
    jogador.x = round(novo_x)
    if dentro_do_piso(jogador) and jogador.collidelist(obstaculos) == -1:
        posicao.x = novo_x
    else:
        jogador.x = x_anterior


    y_anterior = jogador.y
    novo_y = max(arena.top, min(posicao.y + direcao.y, arena.bottom - jogador.height))
    jogador.y = round(novo_y)
    if dentro_do_piso(jogador) and jogador.collidelist(obstaculos) == -1:
        posicao.y = novo_y
    else:
        jogador.y = y_anterior




def posicionar_coletavel(ocupados):
    coletavel = pygame.Rect(0, 0, 2 * raio_coletavel, 2 * raio_coletavel)
    limite_x = arena.right - coletavel.width
    limite_y = arena.bottom - coletavel.height


    for tentativa in range(100):
        coletavel.x = random.randint(arena.left, limite_x)
        coletavel.y = random.randint(arena.top, limite_y)
        if dentro_do_piso(coletavel) and coletavel.collidelist(ocupados) == -1:
            return coletavel


    ocupados_ordenados = sorted(ocupados, key=lambda ocupado: ocupado.left)
    for topo in range(arena.top, limite_y + 1):
        coletavel.top = topo
        esquerda, limite_linha = faixa_piso(coletavel)
        for ocupado in ocupados_ordenados:
            if ocupado.left >= esquerda + coletavel.width:
                break
            if ocupado.top < topo + coletavel.height and ocupado.bottom > topo:
                esquerda = max(esquerda, ocupado.right)
                if esquerda > limite_linha:
                    break
        if esquerda <= limite_linha:
            coletavel.topleft = (esquerda, topo)
            return coletavel


    return None




def comecar_partida():
    jogador = pygame.Rect(0, 0, tamanho_jogador, tamanho_jogador)
    jogador.center = arena.center
    posicao = pygame.Vector2(jogador.topleft)
    coletaveis = []
    proxima_aparicao = pygame.time.get_ticks() + intervalo_atual()
    quantidades = dict.fromkeys(tipos_coletaveis, 0)
    return jogador, posicao, coletaveis, quantidades, 0, proxima_aparicao




def jogar():
    pygame.init()
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    lgc_sons_gerais.carregar_sons()
    # Aplica o volume geral
    config.definir_volume(config.volume)
    video = TelaJogo(
        (largura, altura),
        resolucao_preferida=(largura, altura)
    )
    tela = video.superficie
    pygame.display.set_caption("Verbum Caninum")
    caminho_mapa = Path(__file__).resolve().parent / "assets" / "mapas" / "arena_cidade_neon.png"
    mapa = pygame.image.load(caminho_mapa).convert()
    pygame.draw.lines(mapa, (67, 92, 135), True, contorno_piso, 2)
    relogio = pygame.time.Clock()
    hud = HUD(largura)
    menu = TelaMenu(largura, altura)
    opcoes = TelaOpcoes(largura, altura)
    estado = "menu"
    
    # Se o menu estiver aberto toca a musica
    menu_iniciar_musica = False
    # Incia barulho do botao
    musica_batalha = False



    while estado != "sair":
        eventos = video.eventos()
        pos_mouse = video.posicao_logica(pygame.mouse.get_pos())

        if any(evento.type == pygame.QUIT for evento in eventos):
            estado = "sair"
        elif estado == "menu":

            # Se o menu nao tiver sido iniciado ainda
            if not menu_iniciar_musica:
                lgc_musica.musica_menu_inicial()
                menu_iniciar_musica = True

   
            if any(evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE for evento in eventos):
                estado = "sair"
            else:
                estado = menu.processar_eventos(eventos, pos_mouse)
            if estado == "jogando":

                lgc_sons_gerais.botao_barulho_entrada()     # Barulho de entrada

                # Para a musica de menu
                pygame.mixer.music.stop()

                # Musica de batalha
                lgc_musica.musica_batalha()

                jogador, posicao, coletaveis, quantidades, placar, proxima_aparicao = comecar_partida()
                menu_iniciar_musica = False     # Para quando voltar o jogo iniciar a musica

            elif estado == "opcoes":
                lgc_sons_gerais.botao_barulho_entrada()     # Barulho entrada
                musica_batalha = True       # Para nao ter musica da batalha
                opcoes.abrir()
        elif estado == "opcoes":
            estado = opcoes.processar_eventos(eventos, pos_mouse)
        elif estado == "jogando":
            for evento in eventos:
                if estado != "jogando":
                    break
                hud.processar_evento(evento)
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:

                        lgc_sons_gerais.barulho_botao_saida()       # sons de saida
                        estado = "menu"
                        menu_iniciar_musica = False     # Para quando voltar o jogo iniciar a musica
                    elif evento.key == pygame.K_r:
                        jogador, posicao, coletaveis, quantidades, placar, proxima_aparicao = comecar_partida()


        tela.fill((9, 15, 32))
        if estado == "menu":
            menu.desenhar(tela, pos_mouse)
        elif estado == "opcoes":
            opcoes.desenhar(tela, pos_mouse)
        elif estado == "jogando":
            menu_iniciar_musica = True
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
                    lgc_sons_gerais.som_dos_coletaveis(nome)        # Funcao som dos coletaveis
                    quantidades[nome] += 1
                    placar += pontos_por_coletavel
                else:
                    restantes.append((coletavel, nome))
            coletaveis = restantes


            tela.blit(mapa, arena.topleft)
            pygame.draw.line(tela, (33, 58, 84), (0, arena.top - 1), (largura - 1, arena.top - 1))
            for coletavel, nome in coletaveis:
                pygame.draw.circle(tela, tipos_coletaveis[nome], coletavel.center, raio_coletavel)
            pygame.draw.rect(tela, (251, 83, 100), jogador)


            hud.desenhar(tela, placar, quantidades, tipos_coletaveis, pos_mouse)


        if estado != "sair":
            video.apresentar()
            relogio.tick(60)

    pygame.quit()




if __name__ == "__main__":
    jogar()