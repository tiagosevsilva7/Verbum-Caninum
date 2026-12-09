import pygame

from constantes import ALTURA, ASSETS, LARGURA
from interface.hud import ALTURA_FAIXA

CONTORNO_PISO = [
    (283, 103), (1603, 103), (1692, 197), (1708, 292), (1740, 343),
    (1700, 387), (1697, 476), (1697, 582), (1707, 600), (1682, 670),
    (1682, 809), (1619, 850), (1484, 857), (1409, 908), (543, 908),
    (476, 876), (414, 846), (301, 839), (263, 779), (158, 730),
    (158, 603), (153, 512), (157, 395), (197, 349), (199, 265),
    (246, 243), (276, 172),
]


class Arena:
    def __init__(self):
        self.rect = pygame.Rect(0, ALTURA_FAIXA, LARGURA, ALTURA - ALTURA_FAIXA)
        self.mapa = pygame.image.load(ASSETS / "mapas" / "arena_cidade_neon.png").convert()
        self.obstaculos = [
            pygame.Rect(x, y + self.rect.top, largura, altura)
            for x, y, largura, altura in ((337, 273, 251, 81), (1392, 320, 79, 233), (604, 665, 268, 89))
        ]
        self.inicio = (self.rect.centerx, self.rect.bottom - 150)
        self.area_chefes = pygame.Rect(210, self.rect.top + 125, 1450, 770)
        self.faixas = self.medir_piso()

    def medir_piso(self):
        piso = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.polygon(piso, (255, 255, 255), CONTORNO_PISO)
        esquerda = [self.rect.right] * self.rect.height
        direita = [self.rect.left] * self.rect.height
        for x, y in pygame.mask.from_surface(piso).outline():
            esquerda[y] = min(esquerda[y], x)
            direita[y] = max(direita[y], x + 1)
        return list(zip(esquerda, direita))

    def posicao_valida(self, caixa):
        if not self.rect.contains(caixa) or caixa.collidelist(self.obstaculos) != -1:
            return False
        inicio = caixa.top - self.rect.top
        fim = caixa.bottom - self.rect.top
        return all(esquerda <= caixa.left and caixa.right <= direita
                   for esquerda, direita in self.faixas[inicio:fim])

    def mover(self, caixa, posicao, deslocamento):
        # Testa cada eixo para permitir deslizar junto às paredes.
        caixa.centerx = round(posicao.x + deslocamento.x)
        if self.posicao_valida(caixa):
            posicao.x += deslocamento.x
        else:
            caixa.centerx = round(posicao.x)

        caixa.centery = round(posicao.y + deslocamento.y)
        if self.posicao_valida(caixa):
            posicao.y += deslocamento.y
        else:
            caixa.centery = round(posicao.y)

    def encontrar_posicao(self, centro, tamanho, ocupados):
        caixa = pygame.Rect(0, 0, tamanho, tamanho)
        caixa.center = centro
        if self.posicao_valida(caixa) and caixa.collidelist(ocupados) == -1:
            return caixa

        pontos = [(x, y) for y in range(self.rect.top + 110, self.rect.bottom, 28)
                  for x in range(self.rect.left + 150, self.rect.right, 28)]
        for ponto in sorted(pontos, key=lambda pos: pygame.Vector2(pos).distance_squared_to(centro)):
            caixa.center = ponto
            if self.posicao_valida(caixa) and caixa.collidelist(ocupados) == -1:
                return caixa

        return None

    def desenhar(self, tela):
        tela.fill((9, 15, 32))
        tela.blit(self.mapa, self.rect)
