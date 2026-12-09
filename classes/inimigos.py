import random
from collections import deque

import pygame

from classes.chefes import Phisher, Ransom, Troia
from classes.chefes.constantes_chefes import PONTOS_PARA_APARECER
from constantes import DANO_CONTATO

CHEFES = (Phisher, Ransom, Troia)
TAMANHO_MALWARE = 42
PASSO = 48


class Malware:
    def __init__(self, centro, velocidade):
        self.posicao = pygame.Vector2(centro)
        self.rect = pygame.Rect(0, 0, TAMANHO_MALWARE, TAMANHO_MALWARE)
        self.rect.center = centro
        self.celula = centro
        self.destino = centro
        self.velocidade = velocidade
        self.tempo = random.random()

    def mover(self, dt, arena, rotas, alvo):
        if self.posicao == self.destino:
            self.celula = self.destino
            self.destino = rotas.get(self.celula, self.celula)
        destino = self.destino
        if self.celula == self.destino and rotas.get(self.celula) == self.celula:
            destino = alvo
        deslocamento = pygame.Vector2(destino) - self.posicao
        if deslocamento.length_squared() > (self.velocidade * dt) ** 2:
            deslocamento.scale_to_length(self.velocidade * dt)
        arena.mover(self.rect, self.posicao, deslocamento)
        if self.posicao.distance_squared_to(self.destino) < 0.001:
            self.posicao.update(self.destino)
        self.tempo += dt

    def desenhar(self, tela, quadros):
        quadro = quadros[int(self.tempo * 8) % len(quadros)]
        tela.blit(quadro, quadro.get_rect(center=self.rect.center))


class Inimigos:
    def __init__(self, arena, quadros, modo_teste):
        self.arena = arena
        self.quadros = quadros
        self.intervalo = 0.22 if modo_teste else 0.65
        self.espera = 0.5
        self.comuns = []
        self.abates = []
        self.chefe = None
        self.chefes_derrotados = 0
        self.celulas = self.montar_grade()
        self.alvo_grade = None
        self.rotas = {}

    def montar_grade(self):
        caixa = pygame.Rect(0, 0, TAMANHO_MALWARE, TAMANHO_MALWARE)
        celulas = set()
        for x in range(self.arena.rect.left, self.arena.rect.right, PASSO):
            for y in range(self.arena.rect.top, self.arena.rect.bottom, PASSO):
                caixa.center = (x, y)
                if self.arena.posicao_valida(caixa):
                    celulas.add((x, y))
        return celulas

    def calcular_rotas(self, alvo):
        # Parte do Byte e marca o próximo passo de cada célula até ele.
        obstaculos = [caixa.inflate(TAMANHO_MALWARE, TAMANHO_MALWARE)
                      for caixa in self.arena.obstaculos]
        candidatos = sorted(self.celulas, key=alvo.distance_squared_to)
        destino = next((ponto for ponto in candidatos
                        if not any(caixa.clipline(alvo, ponto) for caixa in obstaculos)),
                       candidatos[0])
        if destino == self.alvo_grade:
            return
        self.alvo_grade = destino
        self.rotas = {destino: destino}
        fila = deque([destino])
        caixa = pygame.Rect(0, 0, TAMANHO_MALWARE, TAMANHO_MALWARE)
        while fila:
            x, y = fila.popleft()
            for dx, dy in ((PASSO, 0), (-PASSO, 0), (0, PASSO), (0, -PASSO)):
                vizinho = (x + dx, y + dy)
                if vizinho in self.celulas and vizinho not in self.rotas:
                    caixa.center = (x + dx // 2, y + dy // 2)
                    if self.arena.posicao_valida(caixa):
                        self.rotas[vizinho] = (x, y)
                        fila.append(vizinho)

    def invocar_chefe(self, pontos, recompensas):
        proximo = self.chefes_derrotados
        if (self.chefe is None and proximo < len(CHEFES)
                and recompensas == proximo and pontos >= PONTOS_PARA_APARECER[proximo]):
            self.comuns.clear()
            self.chefe = CHEFES[proximo](self.arena.area_chefes, self.arena.rect)

    def atualizar(self, dt, jogador, pontos, recompensas):
        self.invocar_chefe(pontos, recompensas)
        if self.chefe is not None:
            for acerto in self.chefe.atualizar(dt, jogador.rect):
                jogador.receber_dano(acerto.dano * DANO_CONTATO, acerto.trava_ms)
            if self.chefe.estado == "morto":
                self.abates.append((self.chefe.pos.copy(), self.chefe.item))
                self.chefes_derrotados += 1
                self.chefe = None
                self.espera = 1
        elif recompensas == self.chefes_derrotados:
            self.atualizar_comuns(dt, jogador)

    def atualizar_comuns(self, dt, jogador):
        self.calcular_rotas(jogador.posicao)
        self.espera -= dt
        if self.espera <= 0 and len(self.comuns) < 18:
            self.aparecer_malware(jogador.posicao)
            self.espera = self.intervalo

        for inimigo in self.comuns:
            inimigo.mover(dt, self.arena, self.rotas, jogador.posicao)
            if inimigo.rect.colliderect(jogador.rect):
                jogador.receber_dano(DANO_CONTATO)

    def aparecer_malware(self, alvo):
        ocupadas = {inimigo.celula for inimigo in self.comuns}
        candidatas = [ponto for ponto in self.rotas if ponto not in ocupadas
                      and 350 ** 2 <= alvo.distance_squared_to(ponto) <= 650 ** 2]
        if candidatas:
            centro = random.choice(candidatas)
            self.comuns.append(Malware(centro, random.uniform(135, 190)))

    def receber_tiro(self, caixa, dano):
        if self.chefe is not None:
            acertou = self.chefe.receber_tiro(caixa, dano)
            self.abates.extend((posicao, None) for posicao in self.chefe.abates)
            self.chefe.abates.clear()
            return acertou

        for inimigo in self.comuns:
            if inimigo.rect.colliderect(caixa):
                self.comuns.remove(inimigo)
                self.abates.append((inimigo.posicao.copy(), None))
                return True
        return False

    def desenhar(self, tela):
        for inimigo in self.comuns:
            inimigo.desenhar(tela, self.quadros)
        if self.chefe is not None:
            recorte = tela.get_clip()
            tela.set_clip(self.arena.rect)
            self.chefe.desenhar(tela)
            tela.set_clip(recorte)
