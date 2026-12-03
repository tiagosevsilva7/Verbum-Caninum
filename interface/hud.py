from pathlib import Path

import pygame


ALTURA_FAIXA = 112
MARGEM = 20
OPACIDADE_PLACAR = 200
OPACIDADE_CONTROLES = 188
COR_TEXTO = (239, 248, 255)
COR_LEGENDA = (189, 222, 246)
COR_CIANO = (97, 226, 255)
CONTROLES = (("WASD", "Mover"), ("R", "Reiniciar"), ("Esc", "Menu"))


class HUD:
    def __init__(self, largura):
        self.controles_abertos = True
        altura_painel = ALTURA_FAIXA - 2 * MARGEM
        self.placar = pygame.Rect(0, MARGEM, 670, altura_painel)
        self.placar.right = largura - MARGEM
        self.controles = pygame.Rect(MARGEM, MARGEM, 540, altura_painel)
        self.aba = pygame.Rect(MARGEM, MARGEM, 249, altura_painel)
        self.cabecalho = pygame.Rect(MARGEM, MARGEM, self.controles.width, 36)

        assets = Path(__file__).resolve().parents[1] / "assets"
        moldura = pygame.image.load(assets / "hud" / "painel_hud.png").convert_alpha()
        self.fundo_placar = pygame.transform.smoothscale(moldura, self.placar.size)
        self.fundo_placar.set_alpha(OPACIDADE_PLACAR)
        self.fundo_controles = pygame.transform.smoothscale(moldura, self.controles.size)
        self.fundo_controles.set_alpha(OPACIDADE_CONTROLES)
        self.fundo_aba = pygame.transform.smoothscale(moldura, self.aba.size)
        self.fundo_aba.set_alpha(OPACIDADE_CONTROLES)

        logo = pygame.image.load(assets / "menu" / "titulo.png").convert_alpha()
        altura_logo = ALTURA_FAIXA - 12
        largura_logo = round(logo.get_width() * altura_logo / logo.get_height())
        self.logo = pygame.transform.smoothscale(logo, (largura_logo, altura_logo))
        self.posicao_logo = self.logo.get_rect(center=(largura // 2, ALTURA_FAIXA // 2))

        self.fonte = pygame.font.Font(None, 34)
        self.fonte_menor = pygame.font.Font(None, 30)
        self.fonte_pontos = pygame.font.Font(None, 40)

    def processar_evento(self, evento):
        alvo = self.cabecalho if self.controles_abertos else self.aba
        clicou = (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
                  and alvo.collidepoint(evento.pos))
        apertou_h = evento.type == pygame.KEYDOWN and evento.key == pygame.K_h
        if clicou or apertou_h:
            self.controles_abertos = not self.controles_abertos

    def desenhar(self, tela, pontos, quantidades, tipos, pos_mouse):
        tela.blit(self.logo, self.posicao_logo)
        self._desenhar_placar(tela, pontos, quantidades, tipos)
        self._desenhar_controles(tela, pos_mouse)

    def _desenhar_placar(self, tela, pontos, quantidades, tipos):
        tela.blit(self.fundo_placar, self.placar)
        x, y = self.placar.topleft
        legenda = self.fonte_menor.render("PONTOS", True, COR_CIANO)
        tela.blit(legenda, (x + 24, y + 11))
        total = self.fonte_pontos.render(str(pontos), True, COR_TEXTO)
        tela.blit(total, (x + 24, y + 35))
        inicio_colunas = x + 178
        pygame.draw.line(tela, (57, 94, 117), (inicio_colunas, y + 13), (inicio_colunas, y + 59))

        largura_coluna = (self.placar.right - 21 - inicio_colunas) / len(tipos)
        for i, (nome, cor) in enumerate(tipos.items()):
            centro = round(inicio_colunas + largura_coluna * (i + .5))
            rotulo = self.fonte_menor.render(nome, True, COR_LEGENDA)
            quantidade = self.fonte.render(str(quantidades[nome]), True, COR_TEXTO)
            tela.blit(rotulo, rotulo.get_rect(midtop=(centro, y + 11)))
            pygame.draw.circle(tela, cor, (centro - quantidade.get_width() // 2 - 12, y + 50), 5)
            tela.blit(quantidade, quantidade.get_rect(center=(centro, y + 50)))

    def _desenhar_controles(self, tela, pos_mouse):
        if self.controles_abertos:
            painel = self.controles
            alvo = self.cabecalho
            fundo = self.fundo_controles
            simbolo = "H −"
        else:
            painel = self.aba
            alvo = self.aba
            fundo = self.fundo_aba
            simbolo = "H +"

        tela.blit(fundo, painel)
        x, y = painel.topleft
        cor_titulo = COR_TEXTO if alvo.collidepoint(pos_mouse) else COR_CIANO
        titulo = self.fonte.render("CONTROLES", True, cor_titulo)
        atalho = self.fonte.render(simbolo, True, cor_titulo)
        centro_y = y + (21 if self.controles_abertos else 36)
        tela.blit(titulo, titulo.get_rect(midleft=(x + 24, centro_y)))
        tela.blit(atalho, atalho.get_rect(midright=(painel.right - 24, centro_y)))

        if self.controles_abertos:
            coluna = x + 24
            for tecla, acao in CONTROLES:
                texto_tecla = self.fonte_menor.render(tecla, True, COR_CIANO)
                texto_acao = self.fonte_menor.render(acao, True, COR_LEGENDA)
                tela.blit(texto_tecla, (coluna, y + 42))
                coluna += texto_tecla.get_width() + 9
                tela.blit(texto_acao, (coluna, y + 42))
                coluna += texto_acao.get_width() + 28
