import pygame

from classes.arena import Arena
from classes.coletaveis import Coletaveis, TAMANHO_ITEM, TIPOS_COLETAVEIS
from classes.inimigos import CHEFES, Inimigos
from classes.player import Player
from configuracoes import config
from constantes import ALTURA, CLOCK, LARGURA, PONTOS_POR_ABATE
from interface.hud import HUD
from interface.hud_chefes import HUDChefes
from interface.introducao import TelaIntroducao
from interface.menu import TelaMenu
from interface.opcoes import TelaOpcoes
from interface.tela import TelaJogo
from utils import lgc_musica, lgc_sons_gerais
from utils.sprites import carregar_quadros


class Partida:
    def __init__(self):
        self.arena = Arena()
        self.byte_quadros = carregar_quadros("byte.png", 5, 76)
        self.malware_quadros = carregar_quadros("malware.png", 4, 68)
        self.imagens_itens = {
            "Pergaminhos": carregar_quadros("pergaminho.png", 1, TAMANHO_ITEM)[0],
            "Turbo": carregar_quadros("turbo.png", 1, TAMANHO_ITEM)[0],
            "Cura": carregar_quadros("cura.png", 1, TAMANHO_ITEM)[0],
        }
        self.hud = HUD(LARGURA)
        self.hud_chefes = HUDChefes(LARGURA, ALTURA, self.arena.rect)
        self.reiniciar()

    def reiniciar(self):
        self.jogador = Player(self.arena.inicio, self.byte_quadros)
        self.inimigos = Inimigos(self.arena, self.malware_quadros, config.modo_teste)
        self.coletaveis = Coletaveis(self.arena, self.imagens_itens)
        self.abates = 0
        self.pontos = 0
        self.vitoria = False
        self.tempo_vitoria = 0
        self.hud_chefes.atualizar(0, None)

    def registrar_abates(self):
        for centro, recompensa in self.inimigos.abates:
            self.abates += 1
            self.pontos += PONTOS_POR_ABATE
            self.coletaveis.registrar_abate(self.abates, centro, recompensa)
        self.inimigos.abates.clear()

    def atualizar(self, dt, direcao, mira, atirando):
        if self.vitoria:
            self.tempo_vitoria += dt
            return
        if self.jogador.vida == 0:
            return

        self.jogador.atualizar(dt, direcao, mira, atirando, self.arena)
        self.jogador.atualizar_tiros(dt, self.arena, self.inimigos)
        self.registrar_abates()
        self.inimigos.atualizar(dt, self.jogador, self.pontos, len(self.coletaveis.recompensas))
        self.registrar_abates()
        if self.jogador.vida > 0:
            self.coletaveis.atualizar(self.jogador)
        self.vitoria = len(self.coletaveis.recompensas) == len(CHEFES)
        self.hud_chefes.atualizar(dt, self.inimigos.chefe)

    def desenhar(self, tela, mira):
        self.arena.desenhar(tela)
        self.coletaveis.desenhar(tela)
        self.inimigos.desenhar(tela)
        self.jogador.desenhar(tela)
        self.hud.desenhar(tela, self.pontos, self.coletaveis.quantidades,
                          TIPOS_COLETAVEIS, mira, self.jogador)
        self.hud_chefes.desenhar_barra(tela, self.inimigos.chefe)
        self.hud_chefes.desenhar_alerta(tela, self.inimigos.chefe)
        self.hud_chefes.desenhar_itens(tela, self.coletaveis.recompensas)
        if self.vitoria:
            self.hud_chefes.desenhar_vitoria(tela, self.tempo_vitoria)
        elif self.jogador.vida == 0:
            self.hud.desenhar_derrota(tela)
        elif len(self.coletaveis.recompensas) < self.inimigos.chefes_derrotados:
            self.hud.indicar_pergaminho(tela)


def jogar():
    pygame.init()
    video = TelaJogo((LARGURA, ALTURA), resolucao_preferida=(LARGURA, ALTURA))
    pygame.display.set_caption("Verbum Caninum")
    menu = TelaMenu(LARGURA, ALTURA)
    opcoes = TelaOpcoes(LARGURA, ALTURA)
    partida = Partida()
    introducao = TelaIntroducao(LARGURA, partida.imagens_itens)
    lgc_sons_gerais.carregar_sons()
    lgc_musica.musica_menu_inicial()

    relogio = pygame.time.Clock()
    estado = "menu"
    while estado != "sair":
        dt = min(relogio.tick(CLOCK) / 1000, 0.04)
        eventos = video.eventos()
        mira = video.posicao_logica(pygame.mouse.get_pos())
        teclas_apertadas = [evento.key for evento in eventos if evento.type == pygame.KEYDOWN]

        if any(evento.type == pygame.QUIT for evento in eventos):
            break
        if estado == "menu":
            estado = "sair" if pygame.K_ESCAPE in teclas_apertadas else menu.processar_eventos(eventos, mira)
            if estado == "jogando":
                lgc_sons_gerais.botao_barulho_entrada()
                estado = "introducao"
            elif estado == "opcoes":
                lgc_sons_gerais.botao_barulho_entrada()
                opcoes.abrir()
            elif estado == "sair":
                lgc_sons_gerais.barulho_botao_saida()
        elif estado == "introducao":
            estado = introducao.processar_eventos(eventos)
            if estado == "jogando":
                lgc_sons_gerais.botao_barulho_entrada()
                partida.reiniciar()
                lgc_musica.musica_batalha()
            elif estado == "menu":
                lgc_sons_gerais.barulho_botao_saida()
        elif estado == "opcoes":
            estado = opcoes.processar_eventos(eventos, mira)
        elif estado == "jogando":
            for evento in eventos:
                partida.hud.processar_evento(evento)
            voltar = pygame.K_ESCAPE in teclas_apertadas
            voltar |= partida.vitoria and pygame.K_RETURN in teclas_apertadas
            if voltar:
                estado = "menu"
                lgc_sons_gerais.barulho_botao_saida()
                lgc_musica.musica_menu_inicial()
            elif pygame.K_r in teclas_apertadas:
                partida.reiniciar()

        tela = video.superficie
        if estado == "menu":
            menu.desenhar(tela, mira)
        elif estado == "introducao":
            introducao.desenhar(tela, mira)
        elif estado == "opcoes":
            opcoes.desenhar(tela, mira)
        elif estado == "jogando":
            teclas = pygame.key.get_pressed()
            direcao = (teclas[pygame.K_d] - teclas[pygame.K_a],
                       teclas[pygame.K_s] - teclas[pygame.K_w])
            clique = pygame.mouse.get_pressed()[0] and partida.arena.rect.collidepoint(mira)
            partida.atualizar(dt, direcao, mira, teclas[pygame.K_SPACE] or clique)
            partida.desenhar(tela, mira)

        if estado != "sair":
            video.apresentar()

    pygame.quit()


if __name__ == "__main__":
    jogar()
