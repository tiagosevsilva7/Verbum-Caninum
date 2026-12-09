import pygame


class TelaJogo:
    def __init__(self, tamanho_base, resolucao_preferida):
        self.tamanho_base = tamanho_base
        self.tela_cheia = False
        largura_monitor, altura_monitor = pygame.display.get_desktop_sizes()[0]
        limite = (min(resolucao_preferida[0], largura_monitor * 9 // 10),
                  min(resolucao_preferida[1], altura_monitor * 9 // 10))
        self.tamanho_janela = self._tamanho_proporcional(limite)
        self.janela = pygame.display.set_mode(self.tamanho_janela, pygame.RESIZABLE)
        self.superficie = pygame.Surface(tamanho_base).convert()
        self.area = self._area_logica()
        self.imagem_escalada = None

    def _tamanho_proporcional(self, tamanho):
        largura, altura = tamanho
        largura_base, altura_base = self.tamanho_base
        escala = min(largura / largura_base, altura / altura_base)
        return max(1, round(largura_base * escala)), max(1, round(altura_base * escala))

    def _area_logica(self):
        tamanho = self._tamanho_proporcional(self.janela.get_size())
        return pygame.Rect((0, 0), tamanho).move(
            (self.janela.get_width() - tamanho[0]) // 2,
            (self.janela.get_height() - tamanho[1]) // 2
        )

    def _alternar_tela_cheia(self):
        if self.tela_cheia:
            self.janela = pygame.display.set_mode(self.tamanho_janela, pygame.RESIZABLE)
        else:
            self.tamanho_janela = pygame.display.get_window_size()
            self.janela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.tela_cheia = not self.tela_cheia

    def posicao_logica(self, pos):
        x, y = pos
        largura_base, altura_base = self.tamanho_base
        return ((x - self.area.left) * largura_base // self.area.width,
                (y - self.area.top) * altura_base // self.area.height)

    def eventos(self):
        eventos = []
        for evento in pygame.event.get():
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_F11:
                self._alternar_tela_cheia()
            else:
                eventos.append(evento)


        self.area = self._area_logica()
        for evento in eventos:
            if evento.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
                evento.pos = self.posicao_logica(evento.pos)
        return eventos

    def apresentar(self):
        imagem = self.superficie
        if self.area.size != self.tamanho_base:
            if self.imagem_escalada is None or self.imagem_escalada.get_size() != self.area.size:
                self.imagem_escalada = pygame.Surface(self.area.size).convert(self.superficie)
            pygame.transform.smoothscale(self.superficie, self.area.size, self.imagem_escalada)
            imagem = self.imagem_escalada
        self.janela.fill((0, 0, 0))
        self.janela.blit(imagem, self.area)
        pygame.display.flip()
