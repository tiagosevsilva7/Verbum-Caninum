import pygame

COR_BOTAO = (52, 152, 219)
COR_HOVER = (41, 128, 185)
COR_SAIR = (231, 76, 60)
COR_SAIR_HOVER = (192, 57, 43)
BRANCO = (255, 255, 255)


class TelaMenu:
    def __init__(self, largura=640, altura=480):
        self.largura = largura
        self.altura = altura
        self.fonte_titulo = pygame.font.SysFont("arial", 46, bold=True)
        self.fonte_botao = pygame.font.SysFont("arial", 24, bold=True)

        largura_btn, altura_btn = 220, 48
        centro_x = self.largura // 2 - largura_btn // 2

        self.btn_jogar = pygame.Rect(centro_x, 200, largura_btn, altura_btn)
        self.btn_opcoes = pygame.Rect(centro_x, 265, largura_btn, altura_btn)
        self.btn_sair = pygame.Rect(centro_x, 330, largura_btn, altura_btn)

    def _desenhar_botao(self, tela, rect, texto, cor_normal, cor_hover, pos_mouse):
        cor = cor_hover if rect.collidepoint(pos_mouse) else cor_normal
        pygame.draw.rect(tela, cor, rect, border_radius=10)

        txt_surf = self.fonte_botao.render(texto, True, BRANCO)
        txt_rect = txt_surf.get_rect(center=rect.center)
        tela.blit(txt_surf, txt_rect)

    def processar_eventos(self, eventos, pos_mouse):
        for evento in eventos:
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.btn_jogar.collidepoint(pos_mouse):
                    return "jogando"
                if self.btn_opcoes.collidepoint(pos_mouse):
                    return "opcoes"
                if self.btn_sair.collidepoint(pos_mouse):
                    return "sair"
        return "menu"

    def desenhar(self, tela, pos_mouse):
        titulo = self.fonte_titulo.render("VERBUM CANINUM", True, BRANCO)
        tela.blit(titulo, titulo.get_rect(center=(self.largura // 2, 110)))

        self._desenhar_botao(tela, self.btn_jogar, "JOGAR", COR_BOTAO, COR_HOVER, pos_mouse)
        self._desenhar_botao(tela, self.btn_opcoes, "OPÇÕES", COR_BOTAO, COR_HOVER, pos_mouse)
        self._desenhar_botao(tela, self.btn_sair, "SAIR", COR_SAIR, COR_SAIR_HOVER, pos_mouse)