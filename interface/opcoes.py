import pygame
from configuracoes import config

# Importtando sons para o menu de opções
from utils import lgc_sons_gerais


FUNDO = (8, 12, 35)
PAINEL = (12, 25, 55)
CIANO = (0, 210, 255)
AZUL = (20, 50, 90)
HOVER = (25, 85, 130)
BRANCO = (240, 248, 255)
VERDE = (40, 220, 140)
CINZA = (150, 170, 200)




class TelaOpcoes:
    def __init__(self, largura=1280, altura=720):
        self.largura = largura
        self.altura = altura
        self.fonte_titulo = pygame.font.SysFont('arial', 54, bold=True)
        self.fonte = pygame.font.SysFont('arial', 28, bold=True)
        self.fonte_pequena = pygame.font.SysFont('arial', 22)
        self.arrastando_volume = False
        self.exibindo_tutorial = False
        self.barra_volume = self._rect(.25, .34, .50, .025)
        self.btn_teste = self._rect(.55, .44, .20, .07)
        self.btn_tutorial = self._rect(.35, .63, .30, .10)
        self.btn_voltar = self._rect(.38, .84, .24, .09)
        self.controles = [
            ('W', 'Mover para cima'),
            ('A', 'Mover para a esquerda'),
            ('S', 'Mover para baixo'),
            ('D', 'Mover para a direita'),
            ('R', 'Reiniciar a partida'),
            ('ESC', 'Voltar ao menu principal'),
        ]


    def _rect(self, x, y, w, h):
        return pygame.Rect(int(self.largura*x), int(self.altura*y),
                           int(self.largura*w), int(self.altura*h))


    def abrir(self):
        self.arrastando_volume = False
        self.exibindo_tutorial = False


    def _ajustar_volume(self, mouse_x):
        config.definir_volume((mouse_x-self.barra_volume.left)/self.barra_volume.width)


    def _voltar(self):
        self.arrastando_volume = False
        if self.exibindo_tutorial:
            self.exibindo_tutorial = False
            return 'opcoes'
        return 'menu'


    def processar_eventos(self, eventos, pos_mouse):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                lgc_sons_gerais.barulho_botao_saida()       # sons de saida
                return self._voltar()
            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos = evento.pos
                if self.btn_voltar.collidepoint(pos):
                    lgc_sons_gerais.barulho_botao_saida()
                    return self._voltar()
                if not self.exibindo_tutorial:
                    if self.barra_volume.inflate(30, 36).collidepoint(pos):
                        self.arrastando_volume = True
                        self._ajustar_volume(pos[0])
                    elif self.btn_teste.collidepoint(pos):
                        lgc_sons_gerais.botao_barulho_entrada()     # som botao entrada
                        config.modo_teste = not config.modo_teste
                    elif self.btn_tutorial.collidepoint(pos):
                        lgc_sons_gerais.botao_barulho_entrada()     # som botao entrada
                        self.exibindo_tutorial = True
                        self.arrastando_volume = False
            elif evento.type == pygame.MOUSEMOTION and self.arrastando_volume:
                self._ajustar_volume(evento.pos[0])
            elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
                if self.arrastando_volume:
                    self._ajustar_volume(evento.pos[0])
                self.arrastando_volume = False
            elif evento.type == pygame.WINDOWFOCUSLOST:
                self.arrastando_volume = False
        return 'opcoes'


    def _texto(self, tela, texto, fonte, cor, x, y):
        imagem = fonte.render(texto, True, cor)
        tela.blit(imagem, imagem.get_rect(center=(int(x), int(y))))


    def _botao(self, tela, rect, texto, pos_mouse, cor=CIANO):
        preenchimento = HOVER if rect.collidepoint(pos_mouse) else PAINEL
        pygame.draw.rect(tela, preenchimento, rect, border_radius=6)
        pygame.draw.rect(tela, cor, rect, 2, border_radius=6)
        self._texto(tela, texto, self.fonte, BRANCO, *rect.center)


    def _titulo(self, tela, texto):
        self._texto(tela, texto, self.fonte_titulo, CIANO,
                    self.largura/2, self.altura*.12)


    def desenhar(self, tela, pos_mouse):
        tela.fill(FUNDO)
        if self.exibindo_tutorial:
            self._titulo(tela, 'COMO JOGAR')
            for i, (tecla, acao) in enumerate(self.controles):
                self._texto(tela, f'{tecla}  —  {acao}', self.fonte, BRANCO,
                            self.largura * .5, self.altura * (.25 + .09 * i))
        else:
            self._titulo(tela, 'OPÇÕES')
            self._texto(tela, f'Volume: {config.volume:.0%}', self.fonte, BRANCO,
                        self.largura * .5, self.altura * .28)
            pygame.draw.rect(tela, PAINEL, self.barra_volume, border_radius=5)
            preenchimento = self.barra_volume.copy()
            preenchimento.width = round(self.barra_volume.width * config.volume)
            pygame.draw.rect(tela, CIANO, preenchimento, border_radius=5)
            self._texto(tela, 'Modo de teste', self.fonte, BRANCO,
                        self.largura * .34, self.btn_teste.centery)
            modo = 'Ligado' if config.modo_teste else 'Desligado'
            cor_modo = VERDE if config.modo_teste else CIANO
            self._botao(tela, self.btn_teste, modo, pos_mouse, cor_modo)
            self._botao(tela, self.btn_tutorial, 'Como jogar', pos_mouse)


        self._botao(tela, self.btn_voltar, 'Voltar', pos_mouse)