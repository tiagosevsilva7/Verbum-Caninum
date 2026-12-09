import pygame

from constantes import DROP_CURA_INTERVALO, DROP_TURBO_INTERVALO
from utils import lgc_sons_gerais

TIPOS_COLETAVEIS = {
    "Pergaminhos": (255, 195, 75),
    "Turbo": (97, 226, 255),
    "Cura": (65, 235, 125),
}
TAMANHO_ITEM = 56


class Coletaveis:
    def __init__(self, arena, imagens):
        self.arena = arena
        self.imagens = imagens
        self.itens = []
        self.quantidades = dict.fromkeys(TIPOS_COLETAVEIS, 0)
        self.recompensas = []

    def soltar(self, nome, centro, recompensa=None):
        ocupados = [caixa for caixa, _, _ in self.itens]
        caixa = self.arena.encontrar_posicao(centro, TAMANHO_ITEM, ocupados)
        if caixa is None:
            caixa = self.arena.encontrar_posicao(centro, TAMANHO_ITEM, [])
        if caixa is not None:
            self.itens.append((caixa, nome, recompensa))

    def registrar_abate(self, total, centro, recompensa):
        if total % DROP_CURA_INTERVALO == 0:
            self.soltar("Cura", centro)
        if total % DROP_TURBO_INTERVALO == 0:
            self.soltar("Turbo", centro)
        if recompensa:
            self.soltar("Pergaminhos", centro, recompensa)

    def atualizar(self, jogador):
        for item in self.itens[:]:
            caixa, nome, recompensa = item
            if not jogador.rect.colliderect(caixa):
                continue
            self.itens.remove(item)
            self.quantidades[nome] += 1
            lgc_sons_gerais.som_dos_coletaveis(nome)
            if nome == "Cura":
                jogador.curar()
            elif nome == "Turbo":
                jogador.ativar_turbo()
            else:
                self.recompensas.append(recompensa)

    def desenhar(self, tela):
        for caixa, nome, _ in self.itens:
            cor = TIPOS_COLETAVEIS[nome]
            pygame.draw.ellipse(tela, cor, (caixa.left, caixa.bottom - 13, caixa.width, 13), 2)
            imagem = self.imagens[nome]
            tela.blit(imagem, imagem.get_rect(center=caixa.center))
