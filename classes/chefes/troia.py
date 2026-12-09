"""
TRÓIA, o Dragão Trojan  (chefão final, o grande inimigo do Byte)
Dropa o ANTIVÍRUS.

FASE 1 - Cavalo de Tróia (vida acima de 50%)
  Ataque 1 - Soldados-vírus:  abre a barriga e solta vírus que perseguem o Byte (dá para destruí-los).
  Ataque 2 - Leque de bits:   rajadas de 0 e 1 em leque na direção do Byte.

TRANSFORMAÇÃO (em 50% de vida): o cavalo racha, o código vaza e ele fica invulnerável por alguns segundos.

FASE 2 - Dragão de código corrompido
  Ataque 1 - Sopro de bits:   fogo de 0 e 1 varrendo a tela (a área do sopro é avisada antes).
  Ataque 2 - Investida:       marca uma faixa no chão, recua e avança em linha reta.
"""
import math
import random

import pygame

from classes.chefes import constantes_chefes as K
from classes.chefes.base import (Acerto, Ataque, Chefe, Projetil, carregar_quadros,
                                 circulo_toca_retangulo, suavizar, testar_projeteis, vetor_para)

CORES_VERDES = ((90, 255, 150), (200, 255, 220), (60, 200, 120), (70, 240, 255))


def _imagens_de_bits():
    zero, um = carregar_quadros("proj_bits.png", 2)
    return zero, um


# ----------------------------------------------------------------------------
# Fase 1 - ataque 1: soldados-vírus
# ----------------------------------------------------------------------------
class Soldado:
    def __init__(self, pos, imagens):
        self.pos = pygame.Vector2(pos)
        self.imagens = imagens
        self.vida = K.SOLDADO_VIDA
        self.t = 0.0
        self.vivo = True
        self.flash = 0.0

    def atualizar(self, dt, jogador):
        self.t += dt
        self.flash = max(0.0, self.flash - dt)
        if self.t < 0.45:                              # sai da barriga caindo
            self.pos.y += 170 * dt
            return
        d = vetor_para(self.pos, jogador.center)
        lado = pygame.Vector2(-d.y, d.x)
        self.pos += (d * K.SOLDADO_VELOCIDADE + lado * math.sin(self.t * 4) * 45) * dt
        if self.t > 14:
            self.vivo = False


class SoldadosVirus(Ataque):
    imobiliza = True

    def __init__(self, chefe):
        super().__init__(chefe)
        self.imagens = carregar_quadros("minion_soldado.png", 2)
        self.soldados = []
        self.lancados = 0
        self.t = 0.0

    def atualizar(self, dt, jogador):
        self.t += dt
        acertos = []
        c = self.chefe
        if self.conjurando:
            c.quadro_forcado = 2                       # barriga aberta
            inicio = 0.8
            if self.lancados < K.SOLDADOS_QUANTIDADE and self.t >= inicio + self.lancados * 0.3:
                desvio = (self.lancados - (K.SOLDADOS_QUANTIDADE - 1) / 2) * 38
                self.soldados.append(Soldado(c.pos + (desvio, 75), self.imagens))
                self.lancados += 1
            if self.lancados >= K.SOLDADOS_QUANTIDADE and self.t >= inicio + K.SOLDADOS_QUANTIDADE * 0.3 + 0.3:
                self.conjurando = False
                c.quadro_forcado = None

        for s in self.soldados:
            s.atualizar(dt, jogador)
            if s.vivo and s.t >= 0.45 and circulo_toca_retangulo(s.pos, 22, jogador):
                acertos.append(Acerto(1, 0, "soldado"))
                s.vivo = False
                c.explosao(s.pos, 12, CORES_VERDES)
        self.soldados = [s for s in self.soldados if s.vivo]
        self.terminou = (not self.conjurando) and not self.soldados
        return acertos

    def receber_tiro(self, retangulo, dano):
        for s in self.soldados:
            if circulo_toca_retangulo(s.pos, 28, retangulo):
                s.vida -= dano
                s.flash = 0.08
                if s.vida <= 0:
                    s.vivo = False
                    self.chefe.explosao(s.pos, 14, CORES_VERDES)
                return True
        return False

    def desenhar(self, tela):
        for s in self.soldados:
            img = self.imagens[int(s.t * 6) % 2]
            tela.blit(img, img.get_rect(center=s.pos))
            if s.flash > 0:
                pygame.draw.circle(tela, (255, 255, 255), s.pos, 24, 3)


# ----------------------------------------------------------------------------
# Fase 1 - ataque 2: leque de bits
# ----------------------------------------------------------------------------
class LequeDeBits(Ataque):
    def __init__(self, chefe):
        super().__init__(chefe)
        self.imgs = _imagens_de_bits()
        self.bits = []
        self.lancadas = 0
        self.t = 0.0

    def atualizar(self, dt, jogador):
        self.t += dt
        c = self.chefe
        if self.lancadas < K.LEQUE_RAJADAS and self.t >= 0.5 + self.lancadas * 0.75:
            origem = c.boca()
            base = vetor_para(origem, jogador.center)
            ang0 = math.atan2(base.y, base.x)
            for i in range(K.LEQUE_BITS):
                ang = ang0 + (i - (K.LEQUE_BITS - 1) / 2) * 0.2
                vel = pygame.Vector2(math.cos(ang), math.sin(ang)) * K.BIT_VELOCIDADE_CAVALO
                self.bits.append(Projetil(origem, vel, [random.choice(self.imgs)], raio=15, vida_s=6))
            self.lancadas += 1
        self.conjurando = self.lancadas < K.LEQUE_RAJADAS
        for b in self.bits:
            b.atualizar(dt)
        acertos = testar_projeteis(self.bits, jogador, "bit")
        self.bits = [b for b in self.bits if not b.fora(c.area_tela)]
        self.terminou = not self.conjurando and not self.bits
        return acertos

    def desenhar(self, tela):
        for b in self.bits:
            b.desenhar(tela)


# ----------------------------------------------------------------------------
# Fase 2 - ataque 1: sopro de bits
# ----------------------------------------------------------------------------
class SoproDeBits(Ataque):
    imobiliza = True
    CARGA = 0.8
    AMPLITUDE = 0.5            # rad para cada lado

    def __init__(self, chefe):
        super().__init__(chefe)
        self.imgs = _imagens_de_bits()
        self.bits = []
        self.t = 0.0
        self.estado = "carregando"
        self.angulo = math.pi / 2
        self.proximo_bit = 0.0

    def atualizar(self, dt, jogador):
        self.t += dt
        c = self.chefe
        origem = c.boca()
        if self.estado == "carregando":
            c.quadro_forcado = 4
            v = vetor_para(origem, jogador.center)
            self.angulo = math.atan2(v.y, v.x)
            if self.t >= self.CARGA:
                self.estado, self.t = "soprando", 0.0
        elif self.estado == "soprando":
            self.proximo_bit -= dt
            while self.proximo_bit <= 0:
                self.proximo_bit += 0.06
                ang = self.angulo + math.sin(self.t * 2.4) * self.AMPLITUDE + random.uniform(-0.04, 0.04)
                vel = pygame.Vector2(math.cos(ang), math.sin(ang)) * K.SOPRO_VELOCIDADE * random.uniform(0.9, 1.1)
                self.bits.append(Projetil(origem, vel, [random.choice(self.imgs)], raio=15, vida_s=6))
            if self.t >= K.SOPRO_DURACAO:
                self.estado = "fim"
                self.conjurando = False
                c.quadro_forcado = None
        for b in self.bits:
            b.atualizar(dt)
        acertos = testar_projeteis(self.bits, jogador, "sopro")
        self.bits = [b for b in self.bits if not b.fora(c.area_tela)]
        self.terminou = self.estado == "fim" and not self.bits
        return acertos

    def desenhar_fundo(self, tela):
        if self.estado != "carregando":
            return
        o = self.chefe.boca()
        progresso = self.t / self.CARGA
        for desvio in (-self.AMPLITUDE, self.AMPLITUDE):
            ang = self.angulo + desvio
            fim = o + pygame.Vector2(math.cos(ang), math.sin(ang)) * 900
            if int(self.t * 12) % 2 or progresso > 0.7:
                pygame.draw.line(tela, (255, 120, 90), o, fim, 2)
        pygame.draw.circle(tela, (255, 190, 90), o, int(10 + 30 * progresso))

    def desenhar(self, tela):
        for b in self.bits:
            b.desenhar(tela)


# ----------------------------------------------------------------------------
# Fase 2 - ataque 2: investida
# ----------------------------------------------------------------------------
class Investida(Ataque):
    controla_posicao = True
    MARCA = 0.9
    RECUO = 0.35
    LARGURA = 120

    def __init__(self, chefe):
        super().__init__(chefe)
        self.restantes = 2 if chefe.vida > chefe.vida_max * 0.25 else 3
        self.estado = "marcando"
        self.t = 0.0
        self.direcao = pygame.Vector2(0, 1)
        self.origem = pygame.Vector2(chefe.pos)
        self.acertou = False

    def atualizar(self, dt, jogador):
        c = self.chefe
        acertos = []
        self.t += dt
        if self.estado == "marcando":
            if self.t < self.MARCA - 0.3:                  # trava a direção 0.3 s antes
                self.direcao = vetor_para(c.pos, jogador.center)
            c.espelhar = self.direcao.x > 0
            c.tremor = 0.05
            if self.t >= self.MARCA:
                self.estado, self.t = "recuando", 0.0
                self.origem = pygame.Vector2(c.pos)
        elif self.estado == "recuando":
            c.pos = self.origem - self.direcao * 110 * suavizar(self.t / self.RECUO)
            if self.t >= self.RECUO:
                self.estado, self.t, self.acertou = "investindo", 0.0, False
        elif self.estado == "investindo":
            c.pos += self.direcao * K.INVESTIDA_VELOCIDADE * dt
            if not self.acertou and c.hitbox().colliderect(jogador):
                self.acertou = True
                acertos.append(Acerto(K.INVESTIDA_DANO, 0, "investida"))
            if random.random() < 0.8:
                c.particulas.append([pygame.Vector2(c.pos) + (random.randint(-60, 60), random.randint(-40, 40)),
                                     random.choice(CORES_VERDES), pygame.Vector2(0, 0), 0.35, 8])
            saiu = not c.area_tela.inflate(500, 500).collidepoint(c.pos)
            if saiu or self.t > 2.2:
                self.estado, self.t = "voltando", 0.0
                self.origem = pygame.Vector2(c.pos)
        elif self.estado == "voltando":
            c.pos = self.origem.lerp(c.casa, suavizar(self.t / 1.1))
            c.espelhar = jogador.centerx > c.pos.x
            if self.t >= 1.1:
                self.restantes -= 1
                if self.restantes > 0:
                    self.estado, self.t = "marcando", 0.0
                else:
                    self.conjurando = False
                    self.terminou = True
        return acertos

    def desenhar_fundo(self, tela):
        if self.estado not in ("marcando", "recuando"):
            return
        c = self.chefe
        d = self.direcao
        lado = pygame.Vector2(-d.y, d.x) * (self.LARGURA / 2)
        inicio = pygame.Vector2(self.origem if self.estado == "recuando" else c.pos)
        fim = inicio + d * 2600
        travado = self.estado == "recuando" or self.t > self.MARCA - 0.3
        if travado or int(self.t * 10) % 2:
            cor = (255, 230, 100) if travado else (255, 90, 110)
            clip_antigo = tela.get_clip()
            tela.set_clip(c.area_tela)
            pygame.draw.line(tela, cor, inicio + lado, fim + lado, 3)
            pygame.draw.line(tela, cor, inicio - lado, fim - lado, 3)
            for k in range(1, 40):                          # "escadinha" de aviso
                p = inicio + d * (k * 70)
                pygame.draw.line(tela, cor, p - lado, p + lado, 2)
            tela.set_clip(clip_antigo)


# ----------------------------------------------------------------------------
# O chefe
# ----------------------------------------------------------------------------
class Troia(Chefe):
    nome = "TRÓIA"
    titulo = "o Dragão Trojan"
    item = "Antivírus"
    item_arquivo = "item_antivirus.png"
    HITBOX = (190, 170)
    HITBOX_DRAGAO = (240, 150)
    para_ao_atacar = True

    def __init__(self, area, area_tela):
        super().__init__(area, area_tela, K.VIDA_TROIA)
        self.forma = "cavalo"                        # cavalo -> (transformando) -> dragao
        self.quadros_cavalo = carregar_quadros("troia_cavalo.png", 4)
        self.quadros_dragao = carregar_quadros("troia_dragao.png", 5)
        self.casa = pygame.Vector2(self.area.centerx, self.area.top + 175)
        self.pos = pygame.Vector2(self.casa)

    # --- identidade que muda com a forma ---------------------------------------
    @property
    def fase(self):
        return 1 if self.forma == "cavalo" else 2

    @property
    def musica(self):
        return "troia_cavalo.wav" if self.forma == "cavalo" else "troia_dragao.wav"

    def hitbox(self):
        r = pygame.Rect(0, 0, *(self.HITBOX if self.forma == "cavalo" else self.HITBOX_DRAGAO))
        r.center = (round(self.pos.x), round(self.pos.y))
        return r

    def boca(self):
        """Ponto de onde saem os bits (muda de lado quando ele se vira)."""
        lado = 1 if self.espelhar else -1
        if self.forma == "cavalo":
            return pygame.Vector2(self.pos.x + lado * 105, self.pos.y - 60)
        return pygame.Vector2(self.pos.x + lado * 150, self.pos.y - 50)

    def quadro_atual(self):
        if self.forma == "cavalo":
            if self.estado == "transformando":
                restante = K.TRANSFORMACAO_TEMPO - self.tempo_estado
                if restante < 1.0 and int(self.tempo_estado * 14) % 2:
                    return self.quadros_dragao[1]          # "pisca" a nova forma
                return self.quadros_cavalo[3]              # cavalo rachado
            if self.quadro_forcado is not None:
                return self.quadros_cavalo[self.quadro_forcado]
            return self.quadros_cavalo[int(self.tempo * 2) % 2]
        if self.quadro_forcado is not None:
            return self.quadros_dragao[self.quadro_forcado]
        return self.quadros_dragao[int(self.tempo * 8) % 4]

    # --- movimento -------------------------------------------------------------
    def mover(self, dt, jogador):
        if self.forma == "cavalo":
            self.pos.x = self.casa.x + math.sin(self.tempo_mov * 0.5) * self.area.width * 0.28
            self.pos.y = self.casa.y + abs(math.sin(self.tempo_mov * 6)) * 4
        else:
            self.pos.x = self.casa.x + math.sin(self.tempo_mov * 0.65) * self.area.width * 0.30
            self.pos.y = self.casa.y + math.sin(self.tempo_mov * 1.6) * 22

    def atualizar(self, dt, jogador):
        acertos = super().atualizar(dt, jogador)
        if not any(a.controla_posicao for a in self.ataques):
            dx = jogador.centerx - self.pos.x
            if dx > 140:
                self.espelhar = True
            elif dx < -140:
                self.espelhar = False
        return acertos

    def novo_ataque(self, jogador):
        if self.forma == "cavalo":
            return SoldadosVirus(self) if self.contador_ataques % 2 == 0 else LequeDeBits(self)
        return SoproDeBits(self) if self.contador_ataques % 2 == 0 else Investida(self)

    # --- transformação ---------------------------------------------------------
    def ao_levar_dano(self):
        if self.forma == "cavalo" and self.vida > 0 and self.vida <= self.vida_max * 0.5:
            self.estado = "transformando"
            self.tempo_estado = 0.0
            self.quadro_forcado = None
            self.ataques.clear()
            self.explosao(self.pos, 30, CORES_VERDES)

    def _transformar(self, dt):
        self.tremor = 0.12
        if random.random() < dt * 25:
            r = self.hitbox()
            ponto = (random.randint(r.left, r.right), random.randint(r.top, r.bottom))
            self.explosao(ponto, 4, CORES_VERDES + ((255, 70, 200),))
        if self.tempo_estado >= K.TRANSFORMACAO_TEMPO:
            self.forma = "dragao"
            self.estado = "lutando"
            self.tempo_estado = 0.0
            self.espera = 1.0
            self.explosao(self.pos, 80, CORES_VERDES + ((255, 70, 200),))

    def comecar_morte(self):
        self.quadro_forcado = None
        super().comecar_morte()
