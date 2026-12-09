"""
GerenciadorChefes: é a única coisa que o main precisa conhecer.

Ele decide QUANDO cada chefe aparece (pela pontuação), toca a música, solta o item
quando o chefe morre, recolhe o item quando o Byte encosta e avisa quando os 3 itens
foram coletados (vitória).

Uso resumido no main (detalhes em CHEFES.md):
    chefes = GerenciadorChefes(arena, area_combate)
    ...
    acertos = chefes.atualizar(dt, jogador, pontos)      # a cada frame
    if chefes.receber_tiro(rect_do_tiro, dano): ...      # para cada tiro do Byte
    chefes.desenhar(tela)
    if chefes.vitoria: ...
"""
import pygame

from classes.chefes import constantes_chefes as K
from classes.chefes.base import PASTA_MUSICA, ItemChefe
from classes.chefes.phisher import Phisher
from classes.chefes.ransom import Ransom
from classes.chefes.troia import Troia

ORDEM_CHEFES = (Phisher, Ransom, Troia)


class GerenciadorChefes:
    def __init__(self, arena, area_combate=None, pontos_para_aparecer=K.PONTOS_PARA_APARECER,
                 posicao_valida=None, volume=None):
        """
        arena            : Rect da arena inteira (a área do mapa)
        area_combate     : Rect onde os chefes passeiam e atacam (o piso onde o Byte anda)
        posicao_valida   : função opcional f(rect) -> bool, para o item não cair dentro de obstáculo
        volume           : função opcional que devolve o volume da música (0.0 a 1.0)
        """
        self.arena = pygame.Rect(arena)
        self.area = pygame.Rect(area_combate) if area_combate else self.arena.inflate(-300, -260)
        self.pontos_para_aparecer = pontos_para_aparecer
        self.posicao_valida = posicao_valida
        self.volume = volume
        self.reiniciar()

    # --- estado --------------------------------------------------------------
    def reiniciar(self):
        self.chefe = None
        self.proximo = 0                 # índice do próximo chefe
        self.itens = []                  # itens no chão esperando o Byte
        self.coletados = []              # nomes dos itens que o Byte já pegou
        self.derrotados = 0
        self.musica_atual = None
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass

    @property
    def em_luta(self):
        """True enquanto há um chefe na arena (use para pausar o spawn de inimigos comuns)."""
        return self.chefe is not None

    @property
    def vitoria(self):
        return len(self.coletados) >= len(ORDEM_CHEFES)

    # --- controle ------------------------------------------------------------
    def invocar(self, indice):
        """Faz o chefe de índice 0, 1 ou 2 aparecer agora (usado pela pontuação e nos testes)."""
        self.itens.clear()
        self.chefe = ORDEM_CHEFES[indice](self.area, self.arena)
        self.proximo = indice
        self._tocar(self.chefe.musica)

    def atualizar(self, dt, jogador, pontos=0):
        """Devolve a lista de Acerto (dano no Byte). Chame uma vez por frame."""
        acertos = []

        if (self.chefe is None and not self.itens and not self.vitoria
                and self.proximo < len(ORDEM_CHEFES)
                and pontos >= self.pontos_para_aparecer[self.proximo]):
            self.invocar(self.proximo)

        if self.chefe is not None:
            acertos = self.chefe.atualizar(dt, jogador)
            if self.chefe.musica != self.musica_atual:       # Tróia troca de música no dragão
                self._tocar(self.chefe.musica)
            if self.chefe.estado == "morto":
                self._dropar(self.chefe)
                self.chefe = None
                self.derrotados += 1
                self.proximo += 1
                self._parar_musica()

        for item in self.itens[:]:
            item.atualizar(dt)
            if item.rect.colliderect(jogador):
                self.coletados.append(item.nome)
                self.itens.remove(item)
        return acertos

    def receber_tiro(self, retangulo, dano=1):
        return self.chefe is not None and self.chefe.receber_tiro(retangulo, dano)

    def desenhar(self, tela):
        recorte_antigo = tela.get_clip()
        tela.set_clip(self.arena)
        for item in self.itens:
            item.desenhar(tela)
        if self.chefe is not None:
            self.chefe.desenhar(tela)
        tela.set_clip(recorte_antigo)

    # --- internos ------------------------------------------------------------
    def _dropar(self, chefe):
        pos = pygame.Vector2(chefe.pos)
        pos.x = max(self.area.left + 60, min(pos.x, self.area.right - 60))
        pos.y = max(self.area.top + 60, min(pos.y, self.area.bottom - 60))
        candidatos = [pos, (self.area.centerx, self.area.centery)]
        for dx, dy in ((0, 120), (160, 0), (-160, 0), (0, 240), (300, 120), (-300, 120)):
            candidatos.append((pos.x + dx, pos.y + dy))
        escolhido = candidatos[0]
        if self.posicao_valida:
            for c in candidatos:
                teste = pygame.Rect(0, 0, 72, 72)
                teste.center = c
                if self.posicao_valida(teste):
                    escolhido = c
                    break
        self.itens.append(ItemChefe(chefe.item, chefe.item_arquivo, escolhido))

    def _tocar(self, arquivo):
        self.musica_atual = arquivo
        try:
            pygame.mixer.music.load(str(PASTA_MUSICA / arquivo))
            pygame.mixer.music.set_volume(self.volume() if self.volume else 0.6)
            pygame.mixer.music.play(-1)
        except pygame.error:
            pass       # sem placa de som / mixer não iniciado: o jogo segue sem música

    def _parar_musica(self):
        self.musica_atual = None
        try:
            pygame.mixer.music.fadeout(1200)
        except pygame.error:
            pass
