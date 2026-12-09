"""
RANSOM, o Cadeado Sequestrador  (chefão 2)
Ransomware: "seus arquivos foram criptografados". Dropa o FIREWALL.

Ataque 1 - Raio de criptografia: mira no Byte, trava a mira e dispara. Quem leva fica 1 s sem controle.
Ataque 2 - Botnet: ondas de mini-bots em formação (linha, anel, V e, na fase 2, parede lateral).
"""
import math
import random

import pygame

from classes.chefes import constantes_chefes as K
from classes.chefes.base import (Acerto, Ataque, Chefe, Projetil, carregar_quadros,
                                 distancia_ponto_segmento, testar_projeteis, vetor_para)


# ----------------------------------------------------------------------------
# Ataque 1: raio de criptografia
# ----------------------------------------------------------------------------
class RaioDeCriptografia(Ataque):
    imobiliza = True
    COMPRIMENTO = 2400

    def __init__(self, chefe):
        super().__init__(chefe)
        fase2 = chefe.fase == 2
        self.tiros = K.RAIO_TIROS_FASE2 if fase2 else K.RAIO_TIROS_FASE1
        self.tempo_mira = K.RAIO_TEMPO_MIRA * (0.8 if fase2 else 1.0)
        # na fase 2 cada disparo vira um "leque" de 3 raios
        self.desvios = (-0.4, 0.0, 0.4) if fase2 else (0.0,)
        self.indice = 0
        self.estado = "mirando"            # mirando -> fogo -> pausa
        self.t = 0.0
        self.angulo = math.pi / 2
        self.acertou = False
        self.area_tela = chefe.area_tela

    def origem(self):
        return pygame.Vector2(self.chefe.pos.x, self.chefe.pos.y + 40)

    def _pontas(self):
        o = self.origem()
        for desvio in self.desvios:
            ang = self.angulo + desvio
            yield o, o + pygame.Vector2(math.cos(ang), math.sin(ang)) * self.COMPRIMENTO

    def atualizar(self, dt, jogador):
        acertos = []
        self.t += dt
        if self.estado == "mirando":
            # acompanha o Byte e trava a mira 0.35 s antes de disparar
            if self.t < self.tempo_mira - 0.35:
                v = vetor_para(self.origem(), jogador.center)
                self.angulo = math.atan2(v.y, v.x)
            if self.t >= self.tempo_mira:
                self.estado, self.t, self.acertou = "fogo", 0.0, False
        elif self.estado == "fogo":
            if not self.acertou:
                for a, b in self._pontas():
                    if distancia_ponto_segmento(jogador.center, a, b) <= K.RAIO_LARGURA / 2 + 10:
                        self.acertou = True
                        acertos.append(Acerto(1, K.RAIO_TRAVA_MS, "raio"))
                        break
            if self.t >= K.RAIO_TEMPO_DISPARO:
                self.estado, self.t = "pausa", 0.0
                self.indice += 1
                if self.indice >= self.tiros:
                    self.conjurando = False
                    self.terminou = True
        elif self.estado == "pausa":
            if self.t >= 0.25:
                self.estado, self.t = "mirando", 0.0
        return acertos

    def desenhar(self, tela):
        if self.terminou or self.estado == "pausa":
            return
        clip_antigo = tela.get_clip()
        tela.set_clip(self.area_tela)
        for a, b in self._pontas():
            if self.estado == "mirando":
                travado = self.t >= self.tempo_mira - 0.35
                if not travado or int(self.t * 20) % 2:
                    cor = (255, 240, 120) if travado else (255, 90, 110)
                    pygame.draw.line(tela, cor, a, b, 4 if travado else 2)
            else:
                pygame.draw.line(tela, (255, 50, 80), a, b, K.RAIO_LARGURA)
                pygame.draw.line(tela, (255, 170, 180), a, b, int(K.RAIO_LARGURA * 0.55))
                pygame.draw.line(tela, (255, 255, 255), a, b, int(K.RAIO_LARGURA * 0.2))
        if self.estado == "fogo":
            o = self.origem()
            pygame.draw.circle(tela, (255, 70, 90), o, 38)
            pygame.draw.circle(tela, (255, 255, 255), o, 20)
        tela.set_clip(clip_antigo)


# ----------------------------------------------------------------------------
# Ataque 2: botnet (DDoS de mini-bots)
# ----------------------------------------------------------------------------
class Botnet(Ataque):
    def __init__(self, chefe):
        super().__init__(chefe)
        self.area = chefe.area
        self.imagens = carregar_quadros("proj_minibot.png", 2)
        self.fase2 = chefe.fase == 2
        self.ondas = ["linha", "anel", "v"] + (["lateral", "linha"] if self.fase2 else [])
        self.intervalo = 1.5 if self.fase2 else 1.9
        self.proxima = 0
        self.t = 0.0
        self.bots = []

    def _bot(self, pos, vel):
        return Projetil(pos, vel, self.imagens, raio=18, dano=1, vida_s=10, fps=6)

    def _linha(self):
        n = 11
        passo = self.area.width / n
        buraco = random.randint(1, n - 4)
        for i in range(n):
            if buraco <= i < buraco + 2:
                continue                                       # buraco para o Byte passar
            x = self.area.left + (i + 0.5) * passo
            self.bots.append(self._bot((x, self.area.top - 10), (0, K.BOT_VELOCIDADE)))

    def _anel(self):
        origem = pygame.Vector2(self.chefe.pos.x, self.chefe.pos.y + 30)
        quantidade = 16 if self.fase2 else 14
        giro = random.uniform(0, math.tau)
        for i in range(quantidade):
            ang = giro + i * math.tau / quantidade
            self.bots.append(self._bot(origem, pygame.Vector2(math.cos(ang), math.sin(ang)) * K.BOT_VELOCIDADE * 1.05))

    def _v(self, jogador):
        origem = pygame.Vector2(self.chefe.pos.x, self.chefe.pos.y + 40)
        d = vetor_para(origem, jogador.center)
        lado = pygame.Vector2(-d.y, d.x)
        for k in range(-3, 4):
            pos = origem - d * abs(k) * 55 + lado * k * 48
            self.bots.append(self._bot(pos, d * K.BOT_VELOCIDADE * 1.25))

    def _lateral(self):
        n = 9
        passo = self.area.height / n
        buraco = random.randint(1, n - 4)
        da_esquerda = random.random() < 0.5
        for i in range(n):
            if buraco <= i < buraco + 2:
                continue
            y = self.area.top + (i + 0.5) * passo
            x = self.area.left - 10 if da_esquerda else self.area.right + 10
            self.bots.append(self._bot((x, y), (K.BOT_VELOCIDADE * (1 if da_esquerda else -1), 0)))

    def atualizar(self, dt, jogador):
        self.t += dt
        if self.proxima < len(self.ondas) and self.t >= self.proxima * self.intervalo:
            tipo = self.ondas[self.proxima]
            if tipo == "linha":
                self._linha()
            elif tipo == "anel":
                self._anel()
            elif tipo == "v":
                self._v(jogador)
            elif tipo == "lateral":
                self._lateral()
            self.proxima += 1
        self.conjurando = self.proxima < len(self.ondas)

        for b in self.bots:
            b.atualizar(dt)
        acertos = testar_projeteis(self.bots, jogador, "bot")
        self.bots = [b for b in self.bots if not b.fora(self.area)]
        self.terminou = self.proxima >= len(self.ondas) and not self.bots
        return acertos

    def desenhar(self, tela):
        for b in self.bots:
            b.desenhar(tela)


# ----------------------------------------------------------------------------
# O chefe
# ----------------------------------------------------------------------------
class Ransom(Chefe):
    nome = "RANSOM"
    titulo = "o Cadeado Sequestrador"
    item = "Firewall"
    item_arquivo = "item_firewall.png"
    musica = "ransom.wav"
    HITBOX = (160, 200)
    para_ao_atacar = True

    def __init__(self, area, area_tela):
        super().__init__(area, area_tela, K.VIDA_RANSOM)
        self.quadros = carregar_quadros("ransom.png", 4)
        self.casa = pygame.Vector2(self.area.centerx, self.area.top + 165)
        self.pos = pygame.Vector2(self.casa)

    def quadro_atual(self):
        atacando = any(a.conjurando for a in self.ataques) or self.estado == "morrendo"
        base = 2 if atacando else 0
        return self.quadros[base + int(self.tempo * 4) % 2]

    def mover(self, dt, jogador):
        self.pos.x = self.casa.x + math.sin(self.tempo_mov * 0.45) * self.area.width * 0.22
        self.pos.y = self.casa.y + math.sin(self.tempo_mov * 1.3) * 10

    def novo_ataque(self, jogador):
        if self.contador_ataques % 2 == 0:
            return RaioDeCriptografia(self)
        return Botnet(self)
