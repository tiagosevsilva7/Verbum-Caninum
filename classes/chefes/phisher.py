"""
PHISHER, o Anzol Falso  (chefão 1)
Peixe-envelope de golpe por e-mail. Dropa a SENHA FORTE.

Ataque 1 - Chuva de iscas:   colunas piscam no chão e, depois do aviso, anzóis despencam.
Ataque 2 - E-mails teleguiados: envelopes perseguem o Byte e explodem.
Abaixo de 50% de vida ele fica mais rápido e os ataques ficam maiores.
"""
import math
import random

import pygame

from classes.chefes import constantes_chefes as K
from classes.chefes.base import (Acerto, Ataque, Chefe, carregar_quadros,
                                 circulo_toca_retangulo, fonte, vetor_para)


# ----------------------------------------------------------------------------
# Ataque 1: chuva de iscas
# ----------------------------------------------------------------------------
class ChuvaDeIscas(Ataque):
    LARGURA_COLUNA = 70

    def __init__(self, chefe):
        super().__init__(chefe)
        self.area = chefe.area
        self.area_tela = chefe.area_tela
        fase2 = chefe.fase == 2
        quantidade = K.ISCAS_FASE2 if fase2 else K.ISCAS_FASE1
        self.aviso = K.ISCA_AVISO * (0.8 if fase2 else 1.0)
        self.imagem = carregar_quadros("proj_anzol.png")[0]
        self.t = 0.0

        # divide a largura em 12 "fatias" e sorteia quais recebem anzol
        fatias = 12
        largura_fatia = self.area.width / fatias
        sorteadas = random.sample(range(fatias), quantidade)
        random.shuffle(sorteadas)
        onda_2 = quantidade // 2 if fase2 else 0       # na fase 2 vêm em duas ondas
        self.iscas = []
        for i, fatia in enumerate(sorteadas):
            atraso = 0.12 * (i % 5) + (self.aviso + 0.6 if onda_2 and i >= onda_2 else 0.0)
            self.iscas.append({
                "x": self.area.left + (fatia + 0.5) * largura_fatia,
                "atraso": atraso, "estado": "espera", "t": 0.0,
                "y": self.area_tela.top - 60, "acertou": False,
            })
        self.aviso_surf = pygame.Surface((self.LARGURA_COLUNA, self.area.height), pygame.SRCALPHA)
        self.aviso_surf.fill((255, 40, 70, 255))

    def atualizar(self, dt, jogador):
        self.t += dt
        acertos = []
        for isca in self.iscas:
            if isca["estado"] == "espera" and self.t >= isca["atraso"]:
                isca["estado"], isca["t"] = "aviso", 0.0
            elif isca["estado"] == "aviso":
                isca["t"] += dt
                if isca["t"] >= self.aviso:
                    isca["estado"] = "caindo"
            elif isca["estado"] == "caindo":
                isca["y"] += K.ISCA_VELOCIDADE * dt
                caixa = pygame.Rect(0, 0, 34, 80)
                caixa.center = (isca["x"], isca["y"])
                if not isca["acertou"] and caixa.colliderect(jogador):
                    isca["acertou"] = True
                    acertos.append(Acerto(1, 0, "anzol"))
                if isca["y"] > self.area.bottom + 90:
                    isca["estado"] = "fim"
        self.conjurando = any(i["estado"] in ("espera", "aviso") for i in self.iscas)
        self.terminou = all(i["estado"] == "fim" for i in self.iscas)
        return acertos

    def desenhar_fundo(self, tela):
        piscando = int(self.t * 10) % 2
        for isca in self.iscas:
            if isca["estado"] == "aviso":
                progresso = isca["t"] / self.aviso
                alpha = (70 if piscando else 130) if progresso < 0.75 else (150 if piscando else 60)
                self.aviso_surf.set_alpha(alpha)
                x = isca["x"] - self.LARGURA_COLUNA / 2
                tela.blit(self.aviso_surf, (x, self.area.top))
                pygame.draw.rect(tela, (255, 90, 110), (x, self.area.top, self.LARGURA_COLUNA, self.area.height), 2)
                # triângulo de alerta no fim da coluna
                cx, cy = isca["x"], self.area.bottom - 34
                pygame.draw.polygon(tela, (255, 220, 60), [(cx, cy - 20), (cx + 22, cy + 18), (cx - 22, cy + 18)])
                texto = fonte(32).render("!", True, (40, 10, 20))
                tela.blit(texto, texto.get_rect(center=(cx, cy + 6)))

    def desenhar(self, tela):
        clip_antigo = tela.get_clip()
        tela.set_clip(self.area_tela)
        for isca in self.iscas:
            if isca["estado"] == "caindo":
                pygame.draw.line(tela, (190, 200, 225), (isca["x"], self.area_tela.top), (isca["x"], isca["y"] - 40), 3)
                tela.blit(self.imagem, self.imagem.get_rect(midtop=(isca["x"], isca["y"] - 48)))
        tela.set_clip(clip_antigo)


# ----------------------------------------------------------------------------
# Ataque 2: e-mails teleguiados
# ----------------------------------------------------------------------------
class Email:
    def __init__(self, pos, vel, fase2):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.estado = "perseguindo"      # perseguindo -> piscando -> explodindo -> fim
        self.t = 0.0
        self.velocidade = K.EMAIL_VELOCIDADE * (1.2 if fase2 else 1.0)
        self.acertou = False


class EmailsTeleguiados(Ataque):
    def __init__(self, chefe):
        super().__init__(chefe)
        self.fase2 = chefe.fase == 2
        self.total = K.EMAILS_FASE2 if self.fase2 else K.EMAILS_FASE1
        self.imagens = carregar_quadros("proj_email.png", 2)
        self.emails = []
        self.lancados = 0
        self.t = 0.0

    def atualizar(self, dt, jogador):
        self.t += dt
        acertos = []
        # lança um e-mail a cada 0.4 s saindo do chefe
        if self.lancados < self.total and self.t >= self.lancados * 0.4:
            ang = random.uniform(math.pi * 0.15, math.pi * 0.85)       # para baixo, em leque
            vel = pygame.Vector2(math.cos(ang), math.sin(ang)) * 300
            if random.random() < 0.5:
                vel.x *= -1
            self.emails.append(Email(self.chefe.pos + (0, 40), vel, self.fase2))
            self.lancados += 1
        self.conjurando = self.lancados < self.total

        for e in self.emails:
            e.t += dt
            if e.estado == "perseguindo":
                alvo = vetor_para(e.pos, jogador.center) * e.velocidade
                e.vel = e.vel.lerp(alvo, min(1.0, 2.6 * dt))
                e.pos += e.vel * dt
                if circulo_toca_retangulo(e.pos, 24, jogador) or e.t >= K.EMAIL_TEMPO_PERSEGUINDO:
                    e.estado, e.t = "piscando", 0.0
            elif e.estado == "piscando":
                e.vel *= 0.92                         # freia e pisca avisando que vai explodir
                e.pos += e.vel * dt
                if e.t >= 0.5:
                    e.estado, e.t = "explodindo", 0.0
            elif e.estado == "explodindo":
                if not e.acertou and circulo_toca_retangulo(e.pos, K.EMAIL_RAIO_EXPLOSAO, jogador):
                    e.acertou = True
                    acertos.append(Acerto(1, 0, "email"))
                if e.t >= 0.3:
                    e.estado = "fim"
        self.emails = [e for e in self.emails if e.estado != "fim"]
        self.terminou = self.lancados >= self.total and not self.emails
        return acertos

    def desenhar(self, tela):
        for e in self.emails:
            if e.estado in ("perseguindo", "piscando"):
                quadro = 1 if (e.estado == "piscando" and int(e.t * 14) % 2) else 0
                img = self.imagens[quadro]
                tela.blit(img, img.get_rect(center=e.pos))
                if e.estado == "piscando":     # mostra o alcance da explosão
                    pygame.draw.circle(tela, (255, 70, 90), e.pos, K.EMAIL_RAIO_EXPLOSAO, 2)
            elif e.estado == "explodindo":
                prog = e.t / 0.3
                raio = int(K.EMAIL_RAIO_EXPLOSAO * (0.5 + 0.5 * prog))
                pygame.draw.circle(tela, (255, 240, 170), e.pos, raio)
                pygame.draw.circle(tela, (255, 140, 60), e.pos, raio, 8)
                pygame.draw.circle(tela, (255, 255, 255), e.pos, int(raio * 0.5))


# ----------------------------------------------------------------------------
# O chefe
# ----------------------------------------------------------------------------
class Phisher(Chefe):
    nome = "PHISHER"
    titulo = "o Anzol Falso"
    item = "Senha Forte"
    item_arquivo = "item_senha_forte.png"
    musica = "phisher.wav"
    HITBOX = (150, 105)

    def __init__(self, area, area_tela):
        super().__init__(area, area_tela, K.VIDA_PHISHER)
        self.quadros = carregar_quadros("phisher.png", 4)
        self.casa = pygame.Vector2(self.area.centerx, self.area.top + 130)
        self.pos = pygame.Vector2(self.casa)

    def quadro_atual(self):
        velocidade_anim = 6 if self.fase == 1 else 10
        return self.quadros[int(self.tempo * velocidade_anim) % 4]

    def mover(self, dt, jogador):
        ritmo = 0.7 if self.fase == 1 else 1.0
        amplitude = self.area.width * 0.30
        self.pos.x = self.casa.x + math.sin(self.tempo_mov * ritmo) * amplitude
        self.pos.y = self.casa.y + math.sin(self.tempo_mov * 1.7) * 16

    def novo_ataque(self, jogador):
        # alterna: chuva, e-mails, chuva, e-mails...
        if self.contador_ataques % 2 == 0:
            return ChuvaDeIscas(self)
        return EmailsTeleguiados(self)
