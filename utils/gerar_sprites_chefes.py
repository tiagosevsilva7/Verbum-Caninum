"""
Gera os sprites (pixel art) dos 3 chefões, dos projéteis e dos itens que eles dropam.

Como funciona: cada desenho é feito numa grade pequena (ex.: 44x38 "pixels"),
ganha um contorno escuro automático e depois é ampliado sem suavização
(NEAREST), que é o que dá o aspecto de pixel art.

Rodar (na raiz do projeto):
    python utils/gerar_sprites_chefes.py

Os PNGs vão para assets/chefes/sprites/. Os quadros de animação ficam lado a lado
na mesma imagem (sprite sheet horizontal).
"""
import os
import random
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

PASTA_SAIDA = Path(__file__).resolve().parents[1] / "assets" / "chefes" / "sprites"

CONTORNO = (14, 8, 28)
TRANSPARENTE = (0, 0, 0, 0)


# ----------------------------------------------------------------------------
# Ferramentas de desenho em baixa resolução
# ----------------------------------------------------------------------------
class Quadro:
    """Uma grade pequena onde desenhamos 'pixel por pixel'."""

    def __init__(self, largura, altura):
        self.s = pygame.Surface((largura, altura), pygame.SRCALPHA)

    def ponto(self, x, y, cor):
        if 0 <= x < self.s.get_width() and 0 <= y < self.s.get_height():
            self.s.set_at((int(x), int(y)), cor)

    def ret(self, x, y, w, h, cor):
        pygame.draw.rect(self.s, cor, (x, y, w, h))

    def poli(self, pontos, cor):
        pygame.draw.polygon(self.s, cor, pontos)

    def circ(self, cx, cy, r, cor):
        pygame.draw.circle(self.s, cor, (cx, cy), r)

    def elipse(self, x, y, w, h, cor):
        pygame.draw.ellipse(self.s, cor, (x, y, w, h))

    def linha(self, a, b, cor, largura=1):
        pygame.draw.line(self.s, cor, a, b, largura)

    def apagar_circ(self, cx, cy, r):
        pygame.draw.circle(self.s, TRANSPARENTE, (cx, cy), r)


def com_contorno(quadro_surface, cor=CONTORNO):
    """Devolve uma cópia 1px maior em cada lado com contorno escuro em volta."""
    w, h = quadro_surface.get_size()
    saida = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
    mascara = pygame.mask.from_surface(quadro_surface, 20)
    silhueta = mascara.to_surface(setcolor=cor, unsetcolor=TRANSPARENTE)
    for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2), (0, 0), (2, 2), (0, 2), (2, 0)):
        saida.blit(silhueta, (dx, dy))
    saida.blit(quadro_surface, (1, 1))
    return saida


def ampliar(surface, escala):
    w, h = surface.get_size()
    return pygame.transform.scale(surface, (w * escala, h * escala))


def folha(quadros, escala):
    """Junta os quadros lado a lado, já com contorno e ampliados."""
    prontos = [ampliar(com_contorno(q.s), escala) for q in quadros]
    w, h = prontos[0].get_size()
    sheet = pygame.Surface((w * len(prontos), h), pygame.SRCALPHA)
    for i, p in enumerate(prontos):
        sheet.blit(p, (i * w, 0))
    return sheet


def salvar(surface, nome):
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    pygame.image.save(surface, str(PASTA_SAIDA / nome))
    print(f"  ok  {nome}  {surface.get_size()}")


# ----------------------------------------------------------------------------
# 1) PHISHER - peixe-envelope com anzol
# ----------------------------------------------------------------------------
def desenhar_phisher(t):
    """t = 0..3 (quadro da animação: rabo e nadadeiras balançam, anzol balança)."""
    q = Quadro(46, 40)
    papel = (246, 238, 255)
    papel_sombra = (196, 184, 232)
    aba = (255, 206, 236)
    aba_linha = (200, 70, 150)
    nadadeira = (236, 62, 166)
    nadadeira_escura = (160, 30, 118)
    prata = (214, 224, 240)
    prata_escura = (140, 154, 184)

    mexe = (0, 1, 2, 1)[t]            # 0..2 -> posição do rabo/nadadeiras
    anzol_x = (-1, 0, 1, 0)[t]        # balanço do anzol

    # Rabo (direita)
    q.poli([(35, 13), (44, 5 + mexe), (41, 19), (44, 33 - mexe), (35, 26)], nadadeira)
    q.poli([(35, 17), (41, 14), (39, 19), (41, 25), (35, 23)], nadadeira_escura)
    # Nadadeira dorsal
    q.poli([(14, 10), (17, 3 - mexe), (21, 8), (25, 1 - mexe), (29, 10)], nadadeira)
    q.poli([(17, 10), (19, 6), (21, 9), (25, 5), (27, 10)], nadadeira_escura)

    # Corpo = envelope
    q.ret(8, 10, 28, 19, papel)
    q.ret(8, 25, 28, 4, papel_sombra)
    # dobras do envelope
    q.linha((8, 28), (22, 19), papel_sombra)
    q.linha((35, 28), (22, 19), papel_sombra)
    # aba (triângulo de cima)
    q.poli([(8, 10), (35, 10), (22, 21)], aba)
    q.linha((8, 10), (22, 21), aba_linha)
    q.linha((35, 10), (22, 21), aba_linha)
    # selo de cera vermelho
    q.circ(22, 20, 3, (230, 40, 70))
    q.circ(21, 19, 1, (255, 130, 150))

    # Boca (lado esquerdo) com dentes
    q.poli([(8, 20), (15, 23), (8, 28)], (40, 4, 24))
    for (x, y) in ((9, 21), (11, 22), (9, 26), (11, 25)):
        q.ponto(x, y, (255, 255, 255))
    q.ponto(13, 23, (255, 255, 255))

    # Olho bravo
    q.circ(16, 14, 3, (255, 255, 255))
    q.ret(14, 14, 2, 2, (255, 40, 70))
    q.linha((11, 9), (19, 12), (60, 10, 50), 2)

    # Nadadeira peitoral
    q.poli([(24, 22), (31, 26 + mexe), (30, 31 + mexe), (22, 27)], nadadeira)

    # Anzol pendurado na boca
    ax = 10 + anzol_x
    q.linha((10, 28), (ax, 33), prata_escura)
    q.linha((ax, 33), (ax, 36), prata)
    q.linha((ax, 36), (ax + 2, 38), prata)
    q.linha((ax + 2, 38), (ax + 5, 38), prata)
    q.linha((ax + 5, 38), (ax + 5, 35), prata)
    q.ponto(ax + 4, 35, prata)
    return q


# ----------------------------------------------------------------------------
# 2) RANSOM - cadeado com tela de resgate
# ----------------------------------------------------------------------------
def desenhar_ransom(modo, alt):
    """modo: 'normal' ou 'ataque' (cadeado aberto, tela vermelha). alt: variação de brilho."""
    q = Quadro(50, 60)
    metal = (124, 134, 164)
    metal_claro = (186, 196, 222)
    metal_escuro = (70, 78, 106)
    laranja = (255, 170, 30)
    preto = (30, 24, 40)
    ataque = modo == "ataque"

    # Haste (arco do cadeado)
    if not ataque:
        centro_y, perna_dir_fim = 17, 26
    else:
        centro_y, perna_dir_fim = 10, 17
    q.circ(25, centro_y, 15, metal_claro)
    q.circ(25, centro_y, 9, TRANSPARENTE)
    q.ret(10, centro_y, 6, 27 - centro_y + 2, metal_claro)
    q.ret(34, centro_y, 6, perna_dir_fim - centro_y, metal_claro)
    q.ret(13, centro_y - 1, 2, 22 - centro_y, metal)          # brilho esquerdo
    q.apagar_circ(25, centro_y, 9)
    q.ret(0, centro_y + 1, 50, 1, TRANSPARENTE) if False else None

    # Corpo
    q.ret(4, 24, 42, 34, metal)
    q.ret(4, 24, 42, 3, metal_claro)
    q.ret(4, 55, 42, 3, metal_escuro)
    # cantos arredondados
    for (x, y) in ((4, 24), (45, 24), (4, 57), (45, 57)):
        q.ponto(x, y, TRANSPARENTE)
    # faixa de perigo
    for i in range(0, 36, 6):
        q.poli([(4 + i, 27), (7 + i, 27), (10 + i, 30), (7 + i, 30)], laranja)
        q.poli([(7 + i, 27), (10 + i, 27), (13 + i, 30), (10 + i, 30)], preto)
    # parafusos
    for (x, y) in ((7, 33), (42, 33), (7, 53), (42, 53)):
        q.circ(x, y, 1, metal_escuro)
        q.ponto(x, y - 1, metal_claro)

    # Tela de "seus arquivos foram criptografados"
    fundo = (96, 10, 24) if ataque else (34, 6, 16)
    if alt:
        fundo = (120, 14, 30) if ataque else (50, 8, 22)
    q.ret(10, 33, 30, 17, fundo)
    q.ret(10, 33, 30, 1, (255, 70, 80))
    # caveira
    caveira = (255, 238, 238)
    q.circ(25, 39, 5, caveira)
    q.ret(22, 42, 7, 4, caveira)
    q.ret(21, 38, 3, 3, (255, 40, 60) if (ataque or alt) else (180, 20, 40))
    q.ret(26, 38, 3, 3, (255, 40, 60) if (ataque or alt) else (180, 20, 40))
    q.ret(24, 41, 2, 2, fundo)
    for x in (23, 25, 27):
        q.ponto(x, 45, fundo)
    # linhas de texto
    cor_txt = (255, 80, 90)
    q.ret(12, 47, 11, 1, cor_txt)
    q.ret(26, 47, 12, 1, cor_txt)
    if alt:
        q.ret(12, 49, 7, 1, cor_txt)
    # varredura (glitch)
    if alt:
        q.ret(10, 36, 30, 1, (255, 120, 130))

    # Buraco da fechadura (boca)
    q.circ(25, 52, 2, preto)
    q.ret(24, 53, 3, 3, preto)
    q.ponto(25, 51, (255, 70, 80))
    return q


# ----------------------------------------------------------------------------
# 3a) TRÓIA - Cavalo de Tróia (fase 1)
# ----------------------------------------------------------------------------
def desenhar_cavalo(modo, t=0):
    """modo: 'normal' | 'escotilha' (barriga aberta) | 'rachado' (prestes a virar dragão)."""
    q = Quadro(64, 60)
    madeira = (178, 112, 58)
    madeira_clara = (222, 156, 90)
    madeira_escura = (110, 64, 36)
    verde = (70, 255, 150)
    verde_escuro = (20, 140, 90)
    bob = (0, 1, 0, 1)[t % 4] if modo == "normal" else 0

    # Rodas e base
    q.ret(8, 46, 50, 4, madeira_escura)
    for cx in (14, 27, 40, 52):
        q.circ(cx, 53, 4, (60, 44, 70))
        q.circ(cx, 53, 2, (150, 150, 180))
        q.ponto(cx, 53, (30, 20, 40))

    # Pernas
    for x in (12, 19, 41, 48):
        q.ret(x, 34, 6, 13, madeira)
        q.ret(x, 34, 2, 13, madeira_clara)
        q.ret(x, 44, 6, 3, madeira_escura)

    # Corpo
    q.ret(10, 20, 48, 17, madeira)
    q.ret(56, 22, 3, 12, madeira)
    q.ret(10, 20, 48, 3, madeira_clara)
    # tábuas
    for y in (26, 31):
        q.ret(10, y, 48, 1, madeira_escura)
    for x in (22, 34, 46):
        q.ret(x, 20, 1, 17, madeira_escura)
    # rabo
    q.poli([(58, 22), (63, 24 + bob), (62, 33), (58, 32)], madeira_escura)
    # Pescoço
    q.poli([(10, 22), (14, 8 + bob), (27, 8 + bob), (30, 22)], madeira)
    q.poli([(10, 22), (14, 8 + bob), (17, 8 + bob), (14, 22)], madeira_clara)
    # Crina (espetos escuros)
    for i in range(5):
        x = 27 + i * 0 + (0 if i % 2 == 0 else 1)
        q.poli([(24 + i, 8 + bob + i * 3), (30 + i, 10 + bob + i * 3), (24 + i, 13 + bob + i * 3)],
               madeira_escura)
    # Cabeça
    q.poli([(2, 9 + bob), (7, 3 + bob), (18, 2 + bob), (26, 7 + bob), (26, 15 + bob),
            (16, 14 + bob), (7, 15 + bob), (2, 13 + bob)], madeira)
    q.ret(4, 4 + bob, 14, 2, madeira_clara)
    q.poli([(19, 2 + bob), (22, -1 + bob), (25, 6 + bob)], madeira_escura)   # orelha
    q.ponto(4, 11 + bob, madeira_escura)                                        # narina
    q.ret(3, 13 + bob, 12, 1, madeira_escura)                                   # boca
    # Olho vermelho de vírus
    q.ret(13, 6 + bob, 5, 4, (30, 0, 10))
    q.ret(14, 7 + bob, 3, 2, (255, 40, 50))
    q.ponto(14, 7 + bob, (255, 200, 200))

    # Circuitos verdes (neon)
    if modo != "rachado":
        caminho = [(14, 25), (20, 25), (20, 30), (31, 30), (31, 24), (44, 24), (44, 34), (54, 34)]
        for a, b in zip(caminho, caminho[1:]):
            q.linha(a, b, verde_escuro)
        for p in caminho[::2]:
            q.ponto(p[0], p[1], verde)
        # dígitos binários no pescoço
        for (x, y) in ((17, 12 + bob), (20, 15 + bob), (17, 18 + bob), (21, 11 + bob)):
            q.ret(x, y, 1, 2, verde)

    # Escotilha na barriga
    if modo == "escotilha":
        q.ret(28, 33, 16, 5, (8, 40, 24))
        q.ret(29, 34, 14, 3, verde)
        q.poli([(27, 37), (45, 37), (47, 45), (25, 45)], madeira_escura)    # porta aberta
        q.poli([(28, 38), (44, 38), (45, 43), (27, 43)], madeira)
        # luz verde saindo
        for x in (30, 34, 38, 42):
            q.ponto(x, 31, verde)
    else:
        q.ret(28, 30, 16, 7, madeira_escura)
        q.ret(29, 31, 14, 5, madeira)
        q.ret(35, 33, 2, 2, verde_escuro)

    # Rachaduras
    if modo == "rachado":
        racha = [(12, 9), (16, 14), (14, 19), (20, 24), (18, 30), (26, 34)]
        for a, b in zip(racha, racha[1:]):
            q.linha(a, b, (10, 0, 20), 2)
            q.linha(a, b, verde)
        racha2 = [(40, 20), (37, 26), (43, 30), (39, 36)]
        for a, b in zip(racha2, racha2[1:]):
            q.linha(a, b, (10, 0, 20), 2)
            q.linha(a, b, (255, 70, 200))
        racha3 = [(52, 21), (50, 27), (55, 33)]
        for a, b in zip(racha3, racha3[1:]):
            q.linha(a, b, (10, 0, 20), 2)
            q.linha(a, b, verde)
    return q


# ----------------------------------------------------------------------------
# 3b) TRÓIA - Dragão de código corrompido (fase 2)
# ----------------------------------------------------------------------------
def desenhar_dragao(asa, glitch_seed, boca=0):
    """asa: 0 (cima) 1 (meio) 2 (baixo) 3 (meio). boca: 0 fechada, 1 aberta."""
    q = Quadro(88, 68)
    roxo = (86, 26, 112)
    roxo_claro = (140, 52, 168)
    roxo_escuro = (48, 14, 72)
    barriga = (236, 74, 110)
    membrana = (168, 30, 92)
    membrana_escura = (96, 16, 70)
    osso = (250, 214, 228)
    ciano = (70, 240, 255)
    verde = (90, 255, 140)
    olho = (210, 255, 70)

    # Asas: ombro -> cotovelo -> ponta, com a membrana "mordida" no fim
    cotovelo_ponta = {0: ((56, 12), (80, 2)), 1: ((60, 20), (87, 17)),
                      2: ((60, 25), (85, 33)), 3: ((60, 20), (87, 17))}
    cot, ponta = cotovelo_ponta[asa]

    def desenhar_asa(ombro, deslocamento, cor_membrana, cor_osso):
        dx, dy = deslocamento
        s = (ombro[0] + dx, ombro[1] + dy)
        e = (cot[0] + dx, cot[1] + dy)
        t = (ponta[0] + dx, ponta[1] + dy)
        base = (s[0] + 20, s[1] + 12)                   # onde a asa volta a encostar no corpo
        pontas_dedos, mordidas = [], []
        for k in range(1, 4):
            bx = t[0] + (base[0] - t[0]) * k / 4
            by = t[1] + (base[1] - t[1]) * k / 4
            pontas_dedos.append((round(bx), round(by)))
            # a "mordida" empurra o ponto para dentro, na direção do ombro
            mx = bx + (s[0] - bx) * 0.22
            my = by + (s[1] - by) * 0.22
            mordidas.append((round(mx), round(my)))
        poligono = [s, e, t]
        for pd, mo in zip(pontas_dedos, mordidas):
            poligono += [pd, mo]
        poligono += [base]
        q.poli(poligono, cor_membrana)
        q.linha(s, e, cor_osso, 2)
        q.linha(e, t, cor_osso, 2)
        for pd in pontas_dedos:
            q.linha(e, pd, cor_osso)

    desenhar_asa((50, 27), (-5, -2), membrana_escura, (190, 150, 180))   # asa de trás
    desenhar_asa((50, 28), (0, 0), membrana, osso)                       # asa da frente

    # Cauda
    cauda = [(60, 40), (68, 46), (76, 46), (82, 40), (84, 32)]
    for i, (a, b) in enumerate(zip(cauda, cauda[1:])):
        q.linha(a, b, roxo, max(2, 6 - i * 1))
    q.poli([(81, 33), (86, 26), (88, 34)], ciano)        # ponta em seta

    # Pernas
    for x in (36, 52):
        q.ret(x, 46, 7, 13, roxo_escuro)
        q.ret(x - 2, 58, 11, 3, roxo)
        for gx in (x - 2, x + 2, x + 6):
            q.ponto(gx, 61, osso)

    # Corpo e barriga
    q.elipse(26, 26, 42, 26, roxo)
    q.elipse(30, 40, 34, 11, barriga)
    for i in range(5):
        q.ret(32 + i * 6, 42, 4, 1, (180, 40, 80))
    q.elipse(30, 28, 30, 8, roxo_claro)

    # Pescoço
    q.poli([(28, 30), (36, 36), (26, 12), (16, 14)], roxo)
    q.poli([(24, 14), (30, 14), (36, 34), (30, 32)], roxo_claro)
    # espinhos ciano nas costas
    for (x, y) in ((28, 11), (32, 17), (35, 23), (40, 28), (48, 26), (56, 28), (62, 33)):
        q.poli([(x, y), (x + 3, y - 5), (x + 5, y + 1)], ciano)

    # Cabeça
    q.poli([(2, 17), (8, 10), (20, 7), (28, 11), (27, 19), (15, 21), (5, 21)], roxo)
    q.poli([(8, 10), (20, 7), (22, 10), (10, 13)], roxo_claro)
    # mandíbula
    abre = 4 if boca else 0
    q.poli([(4, 21 + abre), (15, 21), (24, 19), (22, 25 + abre), (10, 26 + abre)], roxo_escuro)
    if boca:
        q.poli([(4, 20), (22, 19), (15, 22 + abre)], (255, 140, 60))
        for x in (6, 10, 14, 18):
            q.ponto(x, 21, osso)
            q.ponto(x, 24 + abre, osso)
    else:
        for x in (6, 9, 12):
            q.ponto(x, 21, osso)
    # chifres
    q.poli([(22, 8), (30, 1), (28, 10)], osso)
    q.poli([(26, 10), (35, 6), (30, 14)], osso)
    # olho
    q.ret(15, 12, 5, 4, (20, 0, 30))
    q.ret(16, 13, 3, 2, olho)
    q.ponto(16, 13, (255, 255, 255))
    q.ponto(4, 16, roxo_escuro)    # narina

    # Glitch de código (bits e blocos coloridos)
    rnd = random.Random(glitch_seed)
    for _ in range(18):
        x, y = rnd.randint(26, 68), rnd.randint(28, 50)
        cor = rnd.choice((ciano, verde, (255, 70, 200)))
        if q.s.get_at((x, y))[3] > 0:
            q.ret(x, y, 1, rnd.randint(1, 3), cor)
    for _ in range(3):
        x, y = rnd.randint(26, 66), rnd.randint(30, 48)
        if q.s.get_at((x, y))[3] > 0:
            q.ret(x, y, rnd.randint(3, 6), 1, rnd.choice((ciano, (255, 70, 200))))

    # "Tear" horizontal: desloca algumas linhas para parecer imagem corrompida
    copia = q.s.copy()
    for _ in range(3):
        y0 = rnd.randint(14, 56)
        h = rnd.randint(1, 3)
        desloc = rnd.choice((-3, -2, 2, 3))
        faixa = copia.subsurface((0, y0, 88, h)).copy()
        q.s.fill(TRANSPARENTE, (0, y0, 88, h))
        q.s.blit(faixa, (desloc, y0))
    return q


# ----------------------------------------------------------------------------
# Projéteis, minions e itens
# ----------------------------------------------------------------------------
BITS = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
}


def desenhar_bit(digito, cor, cor_clara):
    q = Quadro(7, 9)
    for j, linha in enumerate(BITS[digito]):
        for i, c in enumerate(linha):
            if c == "1":
                q.ponto(1 + i, 1 + j, cor)
    for j, linha in enumerate(BITS[digito]):
        for i, c in enumerate(linha):
            if c == "1" and j in (1, 2):
                q.ponto(1 + i, 1 + j, cor_clara)
    return q


def desenhar_anzol():
    q = Quadro(16, 30)
    prata = (214, 224, 240)
    sombra = (130, 144, 176)
    q.circ(7, 2, 2, (255, 255, 255))                       # argola onde prende o fio
    q.circ(7, 2, 1, TRANSPARENTE)
    q.linha((7, 4), (7, 20), prata, 3)                      # haste
    q.linha((8, 5), (8, 20), sombra, 1)
    curva = [(7, 20), (6, 24), (8, 27), (11, 27), (13, 24)]  # curva do "J"
    for a, b in zip(curva, curva[1:]):
        q.linha(a, b, prata, 3)
    q.poli([(10, 22), (14, 21), (13, 26)], (255, 90, 120))   # farpa vermelha
    q.linha((13, 24), (10, 21), prata, 2)
    return q


def desenhar_email(piscando=False):
    q = Quadro(16, 12)
    papel = (255, 232, 240) if piscando else (246, 238, 255)
    borda = (255, 60, 80) if piscando else (196, 184, 232)
    q.ret(0, 0, 16, 12, papel)
    q.ret(0, 0, 16, 1, borda)
    q.ret(0, 11, 16, 1, borda)
    q.ret(0, 0, 1, 12, borda)
    q.ret(15, 0, 1, 12, borda)
    q.linha((0, 0), (8, 7), (236, 62, 166))
    q.linha((15, 0), (8, 7), (236, 62, 166))
    q.circ(8, 7, 2, (230, 40, 70))
    q.ponto(7, 6, (255, 150, 160))
    return q


def desenhar_minibot(t):
    q = Quadro(14, 14)
    corpo = (150, 70, 200)
    claro = (206, 140, 250)
    q.ret(3, 3, 8, 8, corpo)
    q.ret(3, 3, 8, 2, claro)
    q.ret(1, 5, 2, 4, (90, 40, 130))
    q.ret(11, 5, 2, 4, (90, 40, 130))
    q.ret(4, 6, 2, 2, (255, 50, 60))
    q.ret(8, 6, 2, 2, (255, 50, 60))
    q.ret(6, 0, 2, 3, (255, 200, 60) if t == 0 else (255, 90, 60))     # antena
    q.ret(4 + t, 12, 2, 2, (90, 40, 130))
    q.ret(8 - t, 12, 2, 2, (90, 40, 130))
    return q


def desenhar_soldado(t):
    """Vírus-soldado que sai da barriga do cavalo."""
    q = Quadro(16, 16)
    verde = (60, 220, 120)
    escuro = (20, 120, 70)
    q.circ(8, 8, 5, verde)
    q.circ(8, 9, 3, (110, 255, 170))
    for ang, (dx, dy) in enumerate(((0, -7), (7, 0), (0, 7), (-7, 0), (5, -5), (5, 5), (-5, 5), (-5, -5))):
        q.linha((8, 8), (8 + dx, 8 + dy), escuro)
        q.ponto(8 + dx, 8 + dy, (255, 90, 160))
    q.ret(5, 6, 2, 2, (255, 40, 60))
    q.ret(9, 6, 2, 2, (255, 40, 60))
    q.linha((6, 10 + t), (10, 10 + t), (20, 40, 30))
    q.ret(4, 3, 8, 1, (130, 80, 40))        # capacete
    return q


def desenhar_item_senha():
    q = Quadro(18, 18)
    ouro = (255, 208, 60)
    claro = (255, 242, 150)
    escuro = (190, 130, 20)
    q.circ(6, 7, 5, ouro)
    q.circ(6, 7, 2, TRANSPARENTE)
    q.ret(2, 4, 2, 2, claro)
    q.ret(10, 6, 7, 3, ouro)
    q.ret(10, 8, 7, 1, escuro)
    q.ret(13, 9, 2, 3, ouro)
    q.ret(16, 9, 2, 4, ouro)
    # asteriscos de senha
    for x in (2, 6, 10):
        q.ponto(x, 14, (120, 255, 190))
        q.ponto(x + 1, 15, (120, 255, 190))
        q.ponto(x - 1, 15, (120, 255, 190))
        q.ponto(x + 1, 13, (120, 255, 190))
    return q


def desenhar_item_firewall():
    q = Quadro(18, 18)
    azul = (60, 150, 230)
    azul_claro = (140, 220, 255)
    q.poli([(2, 2), (16, 2), (16, 10), (9, 17), (2, 10)], azul)
    q.poli([(2, 2), (9, 2), (9, 17), (2, 10)], (40, 110, 200))
    q.ret(2, 2, 14, 2, azul_claro)
    # tijolos
    for y in (6, 9, 12):
        q.ret(3, y, 12, 1, (20, 70, 140))
    for (x, y) in ((6, 4), (11, 4), (8, 7), (13, 7), (5, 10), (10, 10)):
        q.ret(x, y, 1, 2, (20, 70, 140))
    # chama
    q.poli([(9, 4), (12, 8), (11, 12), (9, 13), (7, 12), (6, 8)], (255, 140, 30))
    q.poli([(9, 7), (11, 10), (9, 12), (7, 10)], (255, 220, 80))
    return q


def desenhar_item_antivirus():
    q = Quadro(18, 18)
    prata = (226, 234, 250)
    sombra = (130, 146, 184)
    q.linha((3, 14), (14, 3), prata, 3)
    q.linha((4, 15), (15, 4), sombra, 1)
    q.poli([(14, 1), (17, 1), (17, 4), (15, 4)], (255, 255, 255))
    q.linha((2, 8), (8, 14), (255, 208, 60), 2)         # guarda
    q.linha((3, 15), (1, 17), (150, 90, 40), 2)         # cabo
    q.ponto(1, 17, (255, 208, 60))
    # cruz verde (símbolo de proteção)
    q.ret(10, 10, 6, 2, (80, 255, 150))
    q.ret(12, 8, 2, 6, (80, 255, 150))
    return q


# ----------------------------------------------------------------------------
def gerar_tudo():
    pygame.init()
    pygame.display.set_mode((16, 16))
    print("Gerando sprites dos chefões...")

    # Chefões (frames lado a lado) -------------------------------------------
    salvar(folha([desenhar_phisher(i) for i in range(4)], 4), "phisher.png")
    salvar(folha([desenhar_ransom("normal", False), desenhar_ransom("normal", True),
                  desenhar_ransom("ataque", False), desenhar_ransom("ataque", True)], 4),
           "ransom.png")
    salvar(folha([desenhar_cavalo("normal", 0), desenhar_cavalo("normal", 1),
                  desenhar_cavalo("escotilha"), desenhar_cavalo("rachado")], 4),
           "troia_cavalo.png")
    salvar(folha([desenhar_dragao(0, 1), desenhar_dragao(1, 2), desenhar_dragao(2, 3),
                  desenhar_dragao(1, 4), desenhar_dragao(1, 5, boca=1)], 4),
           "troia_dragao.png")

    # Projéteis e minions ----------------------------------------------------
    salvar(folha([desenhar_anzol()], 3), "proj_anzol.png")
    salvar(folha([desenhar_email(False), desenhar_email(True)], 3), "proj_email.png")
    salvar(folha([desenhar_bit("0", (70, 230, 255), (200, 250, 255)),
                  desenhar_bit("1", (90, 255, 140), (210, 255, 225))], 4), "proj_bits.png")
    salvar(folha([desenhar_minibot(0), desenhar_minibot(1)], 3), "proj_minibot.png")
    salvar(folha([desenhar_soldado(0), desenhar_soldado(1)], 3), "minion_soldado.png")

    # Itens dropados ---------------------------------------------------------
    salvar(folha([desenhar_item_senha()], 4), "item_senha_forte.png")
    salvar(folha([desenhar_item_firewall()], 4), "item_firewall.png")
    salvar(folha([desenhar_item_antivirus()], 4), "item_antivirus.png")
    print("Pronto!")


if __name__ == "__main__":
    gerar_tudo()
