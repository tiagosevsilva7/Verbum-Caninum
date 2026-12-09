"""
Elementos de tela ligados aos chefões:
  - barra de vida do chefe (embaixo, no centro)
  - aviso "CHEFÃO" quando ele entra
  - os 3 espaços de itens (Senha Forte, Firewall, Antivírus)
  - tela de vitória "SISTEMA SEGURO"
"""
import math

import pygame

from classes.chefes.base import carregar_quadros, fonte

ITENS = (("Senha Forte", "item_senha_forte.png", "SENHA"),
         ("Firewall", "item_firewall.png", "FIREWALL"),
         ("Antivírus", "item_antivirus.png", "ANTIVÍRUS"))

CIANO = (70, 240, 255)
VERMELHO = (230, 60, 90)


class HUDChefes:
    def __init__(self, largura, altura, arena):
        self.largura = largura
        self.altura = altura
        self.arena = pygame.Rect(arena)
        self.vida_visivel = None            # barra "amarela" que desce atrás da vermelha
        self.tempo = 0.0
        self.imagens = {nome: carregar_quadros(arq)[0] for nome, arq, _ in ITENS}

    def atualizar(self, dt, chefe):
        self.tempo += dt
        if chefe is None:
            self.vida_visivel = None
        else:
            if self.vida_visivel is None:
                self.vida_visivel = chefe.vida
            self.vida_visivel = max(chefe.vida, self.vida_visivel - chefe.vida_max * 0.35 * dt)

    # --- barra de vida ---------------------------------------------------------
    def desenhar_barra(self, tela, chefe):
        if chefe is None or chefe.estado == "morto":
            return
        w, h = 900, 24
        x = (self.largura - w) // 2
        y = self.arena.top + 52          # faixa decorativa do topo: o Byte não anda aqui
        painel = pygame.Rect(x - 12, y - 34, w + 24, h + 46)
        s = pygame.Surface(painel.size, pygame.SRCALPHA)
        pygame.draw.rect(s, (8, 10, 30, 190), s.get_rect(), border_radius=8)
        tela.blit(s, painel)
        pygame.draw.rect(tela, CIANO, painel, 2, border_radius=8)

        nome = fonte(32).render(f"{chefe.nome}  -  {chefe.titulo}", True, (255, 255, 255))
        tela.blit(nome, (x, y - 28))

        pygame.draw.rect(tela, (40, 14, 30), (x, y, w, h))
        frac_amarela = self.vida_visivel / chefe.vida_max if self.vida_visivel is not None else 1
        frac = chefe.vida / chefe.vida_max
        pygame.draw.rect(tela, (255, 200, 70), (x, y, int(w * frac_amarela), h))
        cor = VERMELHO if chefe.estado != "transformando" else (90, 255, 160)
        pygame.draw.rect(tela, cor, (x, y, int(w * frac), h))
        pygame.draw.rect(tela, (255, 255, 255), (x, y, w, h), 2)
        if chefe.nome == "TRÓIA":                           # marca dos 50% (transformação)
            pygame.draw.line(tela, (255, 255, 255), (x + w // 2, y - 4), (x + w // 2, y + h + 4), 3)

    # --- aviso de chefe entrando -----------------------------------------------
    def desenhar_alerta(self, tela, chefe):
        if chefe is None or chefe.estado != "entrando":
            return
        if int(self.tempo * 4) % 2 == 0:
            cor = (255, 70, 90)
        else:
            cor = (255, 220, 70)
        topo = self.arena.centery - 90
        faixa = pygame.Surface((self.arena.width, 130), pygame.SRCALPHA)
        faixa.fill((20, 0, 10, 170))
        tela.blit(faixa, (self.arena.left, topo))
        for lado in (self.arena.left + 120, self.arena.right - 120):
            cy = topo + 65
            pygame.draw.polygon(tela, cor, [(lado, cy - 38), (lado + 44, cy + 34), (lado - 44, cy + 34)])
            ex = fonte(60).render("!", True, (30, 0, 10))
            tela.blit(ex, ex.get_rect(center=(lado, cy + 8)))
        t1 = fonte(84).render("ALERTA: CHEFÃO", True, cor)
        t2 = fonte(46).render(f"{chefe.nome}, {chefe.titulo}", True, (255, 255, 255))
        tela.blit(t1, t1.get_rect(center=(self.arena.centerx, topo + 42)))
        tela.blit(t2, t2.get_rect(center=(self.arena.centerx, topo + 100)))

    # --- espaços dos 3 itens ---------------------------------------------------
    def desenhar_itens(self, tela, coletados, x=None, y=None):
        x = self.arena.left + 26 if x is None else x
        y = self.arena.bottom - 104 if y is None else y
        for i, (nome, _, rotulo) in enumerate(ITENS):
            caixa = pygame.Rect(x + i * 96, y, 84, 84)
            tem = nome in coletados
            fundo = pygame.Surface(caixa.size, pygame.SRCALPHA)
            pygame.draw.rect(fundo, (8, 10, 30, 190), fundo.get_rect(), border_radius=8)
            tela.blit(fundo, caixa)
            pygame.draw.rect(tela, (90, 255, 160) if tem else (90, 100, 150), caixa, 2, border_radius=8)
            img = self.imagens[nome]
            if tem:
                tela.blit(img, img.get_rect(center=(caixa.centerx, caixa.centery - 6)))
            else:
                sombra = img.copy()
                sombra.fill((20, 24, 60, 0), special_flags=pygame.BLEND_RGBA_MULT)
                sombra.fill((60, 70, 120, 0), special_flags=pygame.BLEND_RGB_ADD)
                sombra.set_alpha(150)
                tela.blit(sombra, sombra.get_rect(center=(caixa.centerx, caixa.centery - 6)))
            txt = fonte(20).render(rotulo, True, (255, 255, 255) if tem else (130, 140, 190))
            tela.blit(txt, txt.get_rect(center=(caixa.centerx, caixa.bottom - 9)))

    # --- vitória ---------------------------------------------------------------
    def desenhar_vitoria(self, tela, tempo):
        cobertura = pygame.Surface((self.largura, self.altura), pygame.SRCALPHA)
        cobertura.fill((4, 8, 28, min(215, int(tempo * 200))))
        tela.blit(cobertura, (0, 0))
        if tempo < 0.8:
            return
        cx = self.largura // 2
        brilho = 0.5 + 0.5 * math.sin(tempo * 3)
        titulo = fonte(150).render("SISTEMA SEGURO", True, (int(90 + 100 * brilho), 255, 190))
        tela.blit(titulo, titulo.get_rect(center=(cx, self.altura // 2 - 150)))
        sub = fonte(48).render("Byte derrotou o Tróia e protegeu a rede!", True, (255, 255, 255))
        tela.blit(sub, sub.get_rect(center=(cx, self.altura // 2 - 60)))
        for i, (nome, _, rotulo) in enumerate(ITENS):
            px = cx + (i - 1) * 190
            py = self.altura // 2 + 80 + int(math.sin(tempo * 3 + i) * 8)
            img = pygame.transform.scale(self.imagens[nome], (120, 120))
            tela.blit(img, img.get_rect(center=(px, py)))
            txt = fonte(34).render(rotulo, True, (140, 255, 210))
            tela.blit(txt, txt.get_rect(center=(px, py + 90)))
        if int(tempo * 2) % 2 == 0:
            dica = fonte(40).render("Pressione ENTER para continuar", True, (255, 220, 120))
            tela.blit(dica, dica.get_rect(center=(cx, self.altura - 120)))
