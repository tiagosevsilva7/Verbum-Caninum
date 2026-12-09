"""
Peças comuns a todos os chefões:
  - Acerto:   aviso "o Byte foi atingido" (dano + efeito opcional)
  - Projetil: bolinha que voa em linha reta (bits, mini-bots...)
  - Ataque:   molde para os padrões de ataque
  - Chefe:    molde dos chefões (vida, entrada, morte, desenho, hitbox)
  - ItemChefe: coletável dropado quando o chefe morre
"""
import math
import random
from dataclasses import dataclass
from pathlib import Path

import pygame

from classes.chefes import constantes_chefes as K

RAIZ = Path(__file__).resolve().parents[2]
PASTA_SPRITES = RAIZ / "assets" / "chefes" / "sprites"
PASTA_MUSICA = RAIZ / "assets" / "chefes" / "musica"


# ----------------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------------
@dataclass
class Acerto:
    """Devolvido ao main quando algo do chefe atinge o Byte."""
    dano: int = 1
    trava_ms: int = 0          # > 0 = travar os controles do Byte por esse tempo
    origem: str = ""


_cache_imagens = {}


def carregar_quadros(arquivo, quadros=1):
    """Carrega um sprite sheet horizontal e devolve a lista de quadros."""
    chave = (arquivo, quadros)
    if chave not in _cache_imagens:
        folha = pygame.image.load(str(PASTA_SPRITES / arquivo)).convert_alpha()
        largura = folha.get_width() // quadros
        _cache_imagens[chave] = [
            folha.subsurface((i * largura, 0, largura, folha.get_height())).copy()
            for i in range(quadros)
        ]
    return _cache_imagens[chave]


def vetor_para(origem, destino):
    """Vetor de tamanho 1 apontando de origem para destino."""
    v = pygame.Vector2(destino) - pygame.Vector2(origem)
    if v.length_squared() == 0:
        return pygame.Vector2(0, 1)
    return v.normalize()


def circulo_toca_retangulo(centro, raio, retangulo):
    cx = max(retangulo.left, min(centro[0], retangulo.right))
    cy = max(retangulo.top, min(centro[1], retangulo.bottom))
    return (centro[0] - cx) ** 2 + (centro[1] - cy) ** 2 <= raio ** 2


def distancia_ponto_segmento(p, a, b):
    p, a, b = pygame.Vector2(p), pygame.Vector2(a), pygame.Vector2(b)
    ab = b - a
    tamanho2 = ab.length_squared()
    if tamanho2 == 0:
        return p.distance_to(a)
    t = max(0.0, min(1.0, (p - a).dot(ab) / tamanho2))
    return p.distance_to(a + ab * t)


def clareado(imagem, quanto=60):
    """Cópia da imagem 'acesa' (usada no flash quando o chefe leva dano)."""
    copia = imagem.copy()
    copia.fill((quanto, quanto, quanto, 0), special_flags=pygame.BLEND_RGB_ADD)
    return copia


def suavizar(t):
    """Easing (começa e termina devagar). t entre 0 e 1."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


_fontes = {}


def fonte(tamanho):
    if tamanho not in _fontes:
        _fontes[tamanho] = pygame.font.Font(None, tamanho)
    return _fontes[tamanho]


def testar_projeteis(lista, jogador, origem):
    """Remove da lista os projéteis que acertaram o jogador e devolve os Acertos."""
    acertos = []
    for p in lista[:]:
        if p.toca(jogador):
            acertos.append(Acerto(p.dano, 0, origem))
            lista.remove(p)
    return acertos


# ----------------------------------------------------------------------------
# Projétil genérico
# ----------------------------------------------------------------------------
class Projetil:
    def __init__(self, pos, vel, imagens, raio, dano=1, vida_s=9.0, fps=6):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.imagens = imagens
        self.raio = raio
        self.dano = dano
        self.vida = vida_s
        self.fps = fps
        self.tempo = random.random()

    def atualizar(self, dt):
        self.pos += self.vel * dt
        self.vida -= dt
        self.tempo += dt

    def toca(self, retangulo):
        return circulo_toca_retangulo(self.pos, self.raio, retangulo)

    def fora(self, area):
        return self.vida <= 0 or not area.inflate(240, 240).collidepoint(self.pos)

    def desenhar(self, tela):
        img = self.imagens[int(self.tempo * self.fps) % len(self.imagens)]
        tela.blit(img, img.get_rect(center=self.pos))


# ----------------------------------------------------------------------------
# Ataque (molde)
# ----------------------------------------------------------------------------
class Ataque:
    """
    Todo padrão de ataque herda desta classe.
      conjurando : enquanto True, o chefe "está ocupado" e não começa outro ataque
      terminou   : quando True, o ataque é descartado (já não tem mais nada na tela)
      imobiliza  : se True, o chefe para de se mover enquanto conjura
    """
    imobiliza = False
    controla_posicao = False

    def __init__(self, chefe):
        self.chefe = chefe
        self.conjurando = True
        self.terminou = False

    def atualizar(self, dt, jogador):
        return []

    def desenhar_fundo(self, tela):
        """Avisos no chão (desenhados ANTES do chefe)."""

    def desenhar(self, tela):
        """Projéteis e raios (desenhados DEPOIS do chefe)."""


# ----------------------------------------------------------------------------
# Item dropado
# ----------------------------------------------------------------------------
class ItemChefe:
    def __init__(self, nome, arquivo, pos):
        self.nome = nome
        self.imagem = carregar_quadros(arquivo)[0]
        self.base = pygame.Vector2(pos)
        self.tempo = 0.0
        self.rect = pygame.Rect(0, 0, 72, 72)
        self.rect.center = self.base

    def atualizar(self, dt):
        self.tempo += dt
        self.rect.center = (self.base.x, self.base.y + math.sin(self.tempo * 3) * 6)

    def desenhar(self, tela):
        # brilho pulsante atrás do item
        raio = 52 + int(math.sin(self.tempo * 4) * 6)
        brilho = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)
        for r, a in ((raio, 40), (int(raio * .72), 55), (int(raio * .45), 70)):
            pygame.draw.circle(brilho, (120, 255, 220, a), (raio, raio), r)
        tela.blit(brilho, brilho.get_rect(center=self.rect.center))
        tela.blit(self.imagem, self.imagem.get_rect(center=self.rect.center))


# ----------------------------------------------------------------------------
# Chefe (molde)
# ----------------------------------------------------------------------------
class Chefe:
    """
    Cada chefão herda desta classe e define:
      nome / titulo / item / musica
      quadros          : lista de imagens da animação
      HITBOX           : tamanho da área que recebe tiros e causa dano por contato
      novo_ataque()    : devolve o próximo Ataque
      mover()          : movimento "de passeio" quando não está atacando

    API que o main usa (ver CHEFES.md):
      atualizar(dt, jogador_rect) -> lista de Acerto
      receber_tiro(rect, dano)    -> True se o tiro acertou algo
      desenhar(tela)
    """
    nome = "Chefe"
    titulo = ""
    item = "Item"
    musica = ""
    HITBOX = (150, 150)
    para_ao_atacar = False

    def __init__(self, area, area_tela, vida):
        self.area = pygame.Rect(area)              # onde ele passeia e ataca
        self.area_tela = pygame.Rect(area_tela)    # arena inteira (para recortar raios)
        self.vida_max = vida
        self.vida = vida
        self.casa = pygame.Vector2(self.area.centerx, self.area.top + 150)
        self.pos = pygame.Vector2(self.casa)
        self.estado = "entrando"       # entrando | lutando | transformando | morrendo | morto
        self.tempo = 0.0               # tempo total de vida
        self.tempo_mov = 0.0           # tempo "andando" (para o passeio contínuo)
        self.tempo_estado = 0.0
        self.ataques = []
        self.espera = 1.2
        self.contador_ataques = 0
        self.flash = 0.0
        self.tremor = 0.0
        self.contato_cd = 0.0
        self.particulas = []
        self.espelhar = False
        self.quadro_forcado = None
        self.quadros = []

    # --- coisas que cada chefe sobrescreve ---------------------------------
    @property
    def fase(self):
        return 1 if self.vida > self.vida_max * 0.5 else 2

    def novo_ataque(self, jogador):
        raise NotImplementedError

    def mover(self, dt, jogador):
        pass

    def quadro_atual(self):
        return self.quadros[0]

    def ao_levar_dano(self):
        """Gancho: o Tróia usa para virar dragão."""

    # --- geometria ----------------------------------------------------------
    def hitbox(self):
        r = pygame.Rect(0, 0, *self.HITBOX)
        r.center = (round(self.pos.x), round(self.pos.y))
        return r

    @property
    def vulneravel(self):
        return self.estado == "lutando"

    # --- loop ---------------------------------------------------------------
    def atualizar(self, dt, jogador):
        acertos = []
        self.tempo += dt
        self.tempo_estado += dt
        self.flash = max(0.0, self.flash - dt)
        self.contato_cd = max(0.0, self.contato_cd - dt)
        self.tremor = max(0.0, self.tremor - dt)

        if self.estado == "entrando":
            self._entrar()
        elif self.estado == "lutando":
            self._lutar(dt, jogador, acertos)
        elif self.estado == "transformando":
            self._transformar(dt)
        elif self.estado == "morrendo":
            self._morrer(dt)

        for ataque in self.ataques[:]:
            acertos += ataque.atualizar(dt, jogador)
            if ataque.terminou:
                self.ataques.remove(ataque)

        for p in self.particulas[:]:
            p[0] += p[2] * dt
            p[3] -= dt
            if p[3] <= 0:
                self.particulas.remove(p)
        return acertos

    def _entrar(self):
        progresso = suavizar(self.tempo_estado / K.TEMPO_ENTRADA)
        altura = self.quadro_atual().get_height()
        inicio = pygame.Vector2(self.casa.x, self.area_tela.top - altura / 2 - 20)
        self.pos = inicio.lerp(self.casa, progresso)
        if self.tempo_estado >= K.TEMPO_ENTRADA:
            self.estado = "lutando"
            self.tempo_estado = 0.0

    def _lutar(self, dt, jogador, acertos):
        imobilizado = self.para_ao_atacar and any(a.imobiliza and a.conjurando for a in self.ataques)
        controlado = any(a.controla_posicao for a in self.ataques)
        if not imobilizado and not controlado:
            self.tempo_mov += dt
            self.mover(dt, jogador)

        if not any(a.conjurando for a in self.ataques):
            self.espera -= dt
            if self.espera <= 0:
                self.ataques.append(self.novo_ataque(jogador))
                self.contador_ataques += 1
                self.espera = K.INTERVALO_ATAQUES_FASE1 if self.fase == 1 else K.INTERVALO_ATAQUES_FASE2

        if self.hitbox().colliderect(jogador) and self.contato_cd <= 0:
            acertos.append(Acerto(K.DANO_CONTATO, 0, "contato"))
            self.contato_cd = K.INTERVALO_CONTATO

    def _transformar(self, dt):
        pass

    def _morrer(self, dt):
        self.tremor = 0.2
        if random.random() < dt * 14:
            r = self.hitbox()
            ponto = (random.randint(r.left, r.right), random.randint(r.top, r.bottom))
            self.explosao(ponto, 10)
        if self.tempo_estado >= K.TEMPO_MORTE:
            self.explosao(self.pos, 60)
            self.estado = "morto"

    # --- dano ---------------------------------------------------------------
    def receber_tiro(self, retangulo, dano=1):
        """O main chama isto para cada tiro do Byte. True = o tiro acertou (some)."""
        for ataque in self.ataques:
            if hasattr(ataque, "receber_tiro") and ataque.receber_tiro(retangulo, dano):
                return True
        if not self.vulneravel or not self.hitbox().colliderect(retangulo):
            return False
        self.vida = max(0, self.vida - dano)
        self.flash = 0.05
        self.ao_levar_dano()
        if self.vida <= 0 and self.estado == "lutando":
            self.comecar_morte()
        return True

    def comecar_morte(self):
        self.estado = "morrendo"
        self.tempo_estado = 0.0
        self.ataques.clear()

    # --- partículas ---------------------------------------------------------
    def explosao(self, ponto, quantidade, cores=None):
        cores = cores or ((255, 230, 120), (255, 150, 60), (255, 255, 255), (255, 80, 160))
        for _ in range(quantidade):
            ang = random.uniform(0, math.tau)
            vel = random.uniform(80, 420)
            self.particulas.append([pygame.Vector2(ponto),
                                    random.choice(cores),
                                    pygame.Vector2(math.cos(ang), math.sin(ang)) * vel,
                                    random.uniform(0.35, 0.9),
                                    random.randint(5, 12)])

    # --- desenho ------------------------------------------------------------
    def desenhar(self, tela):
        for ataque in self.ataques:
            ataque.desenhar_fundo(tela)

        img = self.quadro_atual()
        if self.espelhar:
            img = pygame.transform.flip(img, True, False)
        if self.flash > 0:
            img = clareado(img)
        deslocamento = (0, 0)
        if self.tremor > 0:
            deslocamento = (random.randint(-5, 5), random.randint(-4, 4))
        visivel = not (self.estado == "morrendo" and int(self.tempo_estado * 18) % 2)

        # sombra no chão
        sombra = pygame.Surface((img.get_width(), 36), pygame.SRCALPHA)
        pygame.draw.ellipse(sombra, (0, 0, 10, 90), sombra.get_rect())
        base_y = self.pos.y + img.get_height() / 2 + 10
        if self.estado != "entrando":
            tela.blit(sombra, sombra.get_rect(center=(self.pos.x, min(base_y, self.area.bottom - 10))))
        if visivel:
            tela.blit(img, img.get_rect(center=(self.pos.x + deslocamento[0], self.pos.y + deslocamento[1])))

        for ataque in self.ataques:
            ataque.desenhar(tela)
        for pos, cor, _, vida, tam in self.particulas:
            pygame.draw.rect(tela, cor, (pos.x - tam / 2, pos.y - tam / 2, tam, tam))
