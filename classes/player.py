import math

import pygame

from constantes import (CURA_VALOR, DANO_TIRO, INTERVALO_TIRO, TURBO_DURACAO,
                        TURBO_MULTIPLICADOR, VELOCIDADE_BYTE, VELOCIDADE_TIRO, VIDA_BYTE)
from utils import lgc_sons_gerais


class Tiro:
    def __init__(self, origem, direcao, velocidade):
        self.posicao = pygame.Vector2(origem)
        self.velocidade = direcao * velocidade
        self.caixa = pygame.Rect(0, 0, 12, 12)
        self.caixa.center = origem

    def atualizar(self, dt, arena, inimigos):
        deslocamento = self.velocidade * dt
        passos = max(1, math.ceil(deslocamento.length() / 8))
        # Verifica o caminho do tiro mesmo quando o turbo está ligado.
        for _ in range(passos):
            self.posicao += deslocamento / passos
            self.caixa.center = self.posicao
            if not arena.posicao_valida(self.caixa) or inimigos.receber_tiro(self.caixa, DANO_TIRO):
                return False
        return True

    def desenhar(self, tela):
        pygame.draw.circle(tela, (97, 226, 255), self.caixa.center, 7)
        pygame.draw.circle(tela, (245, 255, 255), self.caixa.center, 3)


class Player:
    def __init__(self, centro, quadros):
        self.posicao = pygame.Vector2(centro)
        self.rect = pygame.Rect(0, 0, 42, 42)
        self.rect.center = centro
        self.quadros = quadros
        self.quadros_esquerda = [pygame.transform.flip(quadro, True, False) for quadro in quadros]
        self.vida = VIDA_BYTE
        self.imune = 0
        self.travado = 0
        self.turbo = 0
        self.espera_tiro = 0
        self.animacao = 0
        self.olha_esquerda = False
        self.tiros = []

    def atualizar(self, dt, direcao, mira, atirando, arena):
        self.imune = max(0, self.imune - dt)
        self.travado = max(0, self.travado - dt)
        self.turbo = max(0, self.turbo - dt)
        self.espera_tiro = max(0, self.espera_tiro - dt)
        fator = TURBO_MULTIPLICADOR if self.turbo > 0 else 1
        movimento = pygame.Vector2(direcao)
        if movimento and self.travado == 0:
            arena.mover(self.rect, self.posicao, movimento.normalize() * VELOCIDADE_BYTE * fator * dt)
            self.animacao += dt * fator
            if movimento.x:
                self.olha_esquerda = movimento.x < 0
        else:
            self.animacao = 0

        if atirando and self.espera_tiro == 0:
            direcao_tiro = pygame.Vector2(mira) - self.posicao
            if direcao_tiro:
                self.tiros.append(Tiro(self.posicao, direcao_tiro.normalize(), VELOCIDADE_TIRO * fator))
                self.espera_tiro = INTERVALO_TIRO / fator
                lgc_sons_gerais.som_tiro()

    def atualizar_tiros(self, dt, arena, inimigos):
        self.tiros = [tiro for tiro in self.tiros if tiro.atualizar(dt, arena, inimigos)]

    def receber_dano(self, dano, trava_ms=0):
        if self.imune > 0 or self.vida == 0:
            return
        self.vida = max(0, self.vida - dano)
        self.imune = 1
        self.travado = max(self.travado, trava_ms / 1000)
        lgc_sons_gerais.levou_dano()

    def curar(self):
        self.vida = min(VIDA_BYTE, self.vida + CURA_VALOR)

    def ativar_turbo(self):
        self.turbo = TURBO_DURACAO

    def desenhar(self, tela):
        for tiro in self.tiros:
            tiro.desenhar(tela)
        if self.imune > 0 and int(self.imune * 14) % 2:
            return
        quadros = self.quadros_esquerda if self.olha_esquerda else self.quadros
        indice = 1 + int(self.animacao * 10) % (len(quadros) - 1) if self.animacao else 0
        quadro = quadros[indice]
        tela.blit(quadro, quadro.get_rect(center=self.rect.center))
