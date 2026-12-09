import math
from pathlib import Path
import pygame

# Importa configurações de balanceamento e caminhos de mídia
from constantes import (
    CURA_VALOR,
    DROP_CURA_INTERVALO,
    DROP_TURBO_INTERVALO,
    SONS_COLETAVEIS,
    SPRITES_COLETAVEIS,
    TURBO_DURACAO_MS,
    TURBO_MULT_MOVIMENTO,
    TURBO_MULT_TIRO,
)

# Configurações visuais e de pontuação
TIPOS_COLETAVEIS = {
    "Pergaminhos": (90, 172, 255),
    "Turbo": (255, 80, 96),
    "Cura": (245, 245, 245),
}

CHAVE_ASSET = {
    "Pergaminhos": "pergaminho",
    "Turbo": "turbo",
    "Cura": "cura",
}

CORES_AURA = {
    "Pergaminhos": (255, 195, 75),
    "Turbo": (0, 225, 255),
    "Cura": (65, 235, 125),
}

TAMANHO_ICON = 72
PONTOS_COLETA = 25


# Remove o fundo branco das bordas e ajusta a proporção da imagem
def _preparar_sprite(caminho, tamanho):
    img = pygame.image.load(str(caminho)).convert_alpha()
    w, h = img.get_size()

    if max(w, h) > 200:
        escala = 200 / max(w, h)
        img = pygame.transform.smoothscale(img, (round(w * escala), round(h * escala)))
        w, h = img.get_size()

    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    surf.blit(img, (0, 0))

    visitados = set()
    fila = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
    while fila:
        x, y = fila.pop()
        if (x, y) in visitados or not (0 <= x < w and 0 <= y < h):
            continue
        visitados.add((x, y))

        r, g, b, a = surf.get_at((x, y))
        if a == 0 or (r > 215 and g > 215 and b > 215):
            surf.set_at((x, y), (0, 0, 0, 0))
            fila.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])

    recorte = surf.get_bounding_rect(min_alpha=25)
    if recorte.width > 0 and recorte.height > 0:
        surf = surf.subsurface(recorte).copy()

    rw, rh = surf.get_size()
    escala_final = tamanho / max(rw, rh)
    novo_w, novo_h = round(rw * escala_final), round(rh * escala_final)
    escalado = pygame.transform.smoothscale(surf, (novo_w, novo_h))

    final = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    final.blit(escalado, ((tamanho - novo_w) // 2, (tamanho - novo_h) // 2))
    return final


class GerenciadorColetaveis:
    # Inicializa o gerenciador, mídias e contadores da partida
    def __init__(self, arena=None, obstaculos=None, validador_posicao=None):
        self.arena = arena or pygame.Rect(0, 70, 1920, 1010)
        self.obstaculos = obstaculos or []
        self.validador_posicao = validador_posicao
        self.raiz = Path(__file__).resolve().parent.parent

        self.sprites = self._carregar_sprites()
        self.sons = self._carregar_sons()

        self.itens = []
        self.quantidades = dict.fromkeys(TIPOS_COLETAVEIS, 0)
        self.placar = 0
        self.inimigos_mortos = 0

        self.turbo_fim_ms = 0
        self._jogador_turbo = None

    # Consultas de estado e multiplicadores do Turbo
    def turbo_ativo(self):
        return self.turbo_fim_ms > pygame.time.get_ticks()

    def fator_velocidade(self):
        return TURBO_MULT_MOVIMENTO if self.turbo_ativo() else 1.0

    def fator_tiro(self):
        return TURBO_MULT_TIRO if self.turbo_ativo() else 1.0

    # Conta abates de inimigos e gera Turbo (a cada 10) e Cura (a cada 20)
    def registrar_morte_inimigo(self, pos_centro):
        self.inimigos_mortos += 1

        dropa_turbo = (self.inimigos_mortos % DROP_TURBO_INTERVALO == 0)
        dropa_cura = (self.inimigos_mortos % DROP_CURA_INTERVALO == 0)

        if dropa_turbo:
            offset_x = -42 if dropa_cura else 0
            rect = self._ajustar_posicao(pos_centro[0] + offset_x, pos_centro[1])
            self.itens.append((rect, "Turbo"))

        if dropa_cura:
            rect = self._ajustar_posicao(pos_centro[0] + 42, pos_centro[1])
            self.itens.append((rect, "Cura"))

    # Gera 1 Pergaminho na posição em que o Boss morreu
    def registrar_morte_boss(self, pos_centro):
        rect = self._ajustar_posicao(pos_centro[0], pos_centro[1])
        self.itens.append((rect, "Pergaminhos"))

    # Atualiza tempo do Turbo e verifica colisão do jogador com os itens
    def atualizar(self, jogador):
        agora = pygame.time.get_ticks()

        if self.turbo_fim_ms > 0 and agora >= self.turbo_fim_ms:
            self.turbo_fim_ms = 0
            self._restaurar_turbo(jogador)
            self._jogador_turbo = None

        rect_jogador = getattr(jogador, "rect", jogador)
        restantes = []

        for rect_item, nome in self.itens:
            if rect_jogador.colliderect(rect_item):
                self._tocar_som(nome)
                self.quantidades[nome] += 1
                self.placar += PONTOS_COLETA
                self._aplicar_efeito(nome, jogador, agora)
            else:
                restantes.append((rect_item, nome))

        self.itens = restantes

    # Desenha os itens flutuando sobre uma aura no piso
    def desenhar(self, tela):
        agora = pygame.time.get_ticks()

        for i, (rect_item, nome) in enumerate(self.itens):
            cor = CORES_AURA[nome]
            pulso = math.sin(agora / 220.0 + i)

            aura = pygame.Surface((TAMANHO_ICON + 20, 28), pygame.SRCALPHA)
            raio_x = int(TAMANHO_ICON // 2 + 3 + pulso * 2)
            cx = aura.get_width() // 2
            pygame.draw.ellipse(aura, (*cor, 65), (cx - raio_x, 3, raio_x * 2, 20))
            pygame.draw.ellipse(aura, (*cor, 175), (cx - raio_x, 3, raio_x * 2, 20), 2)
            tela.blit(aura, (rect_item.centerx - cx, rect_item.bottom - 18))

            desloc_y = round(pulso * 4)
            tela.blit(self.sprites[nome], (rect_item.x, rect_item.y + desloc_y))

    # Reinicia itens, contadores e efeitos ao começar nova partida
    def resetar(self):
        if self._jogador_turbo is not None:
            self._restaurar_turbo(self._jogador_turbo)
        self.itens.clear()
        self.quantidades = dict.fromkeys(TIPOS_COLETAVEIS, 0)
        self.placar = 0
        self.inimigos_mortos = 0
        self.turbo_fim_ms = 0
        self._jogador_turbo = None

    # Aplica o efeito do coletável nos atributos do jogador
    def _aplicar_efeito(self, nome, jogador, agora):
        if nome == "Pergaminhos":
            if hasattr(jogador, "pergaminhos"):
                jogador.pergaminhos += 1

        elif nome == "Turbo":
            self.turbo_fim_ms = agora + TURBO_DURACAO_MS
            self._jogador_turbo = jogador
            if hasattr(jogador, "velocidade_base") and hasattr(jogador, "velocidade"):
                jogador.velocidade = jogador.velocidade_base * TURBO_MULT_MOVIMENTO
            if hasattr(jogador, "velocidade_tiro_base") and hasattr(jogador, "velocidade_tiro"):
                jogador.velocidade_tiro = jogador.velocidade_tiro_base * TURBO_MULT_TIRO

        elif nome == "Cura":
            if hasattr(jogador, "vida") and hasattr(jogador, "vida_max"):
                jogador.vida = min(jogador.vida + CURA_VALOR, jogador.vida_max)

    # Restaura as velocidades originais quando o Turbo termina
    def _restaurar_turbo(self, jogador):
        if hasattr(jogador, "velocidade_base") and hasattr(jogador, "velocidade"):
            jogador.velocidade = jogador.velocidade_base
        if hasattr(jogador, "velocidade_tiro_base") and hasattr(jogador, "velocidade_tiro"):
            jogador.velocidade_tiro = jogador.velocidade_tiro_base

    # Mantém a posição do drop dentro da arena e fora de obstáculos
    def _ajustar_posicao(self, x, y):
        rect = pygame.Rect(0, 0, TAMANHO_ICON, TAMANHO_ICON)
        rect.center = (round(x), round(y))
        rect.clamp_ip(self.arena)

        passo_x = 20 if rect.centerx < self.arena.centerx else -20
        passo_y = 20 if rect.centery < self.arena.centery else -20
        for _ in range(15):
            fora_piso = self.validador_posicao and not self.validador_posicao(rect)
            bateu_obstaculo = rect.collidelist(self.obstaculos) != -1
            if not fora_piso and not bateu_obstaculo:
                break
            rect.move_ip(passo_x, passo_y)
            rect.clamp_ip(self.arena)

        return rect

    # Toca o áudio correspondente ao coletável
    def _tocar_som(self, nome):
        if nome in self.sons:
            self.sons[nome].play()

    # Carrega os sprites PNG ou cria círculos de reserva
    def _carregar_sprites(self):
        sprites = {}
        for nome, chave in CHAVE_ASSET.items():
            caminho_rel = SPRITES_COLETAVEIS.get(chave, "")
            caminho = self.raiz / caminho_rel if caminho_rel else None

            if caminho and caminho.exists():
                sprites[nome] = _preparar_sprite(caminho, TAMANHO_ICON)
            else:
                surf = pygame.Surface((TAMANHO_ICON, TAMANHO_ICON), pygame.SRCALPHA)
                pygame.draw.circle(surf, CORES_AURA[nome], (TAMANHO_ICON // 2, TAMANHO_ICON // 2), 22)
                sprites[nome] = surf
        return sprites

    # Carrega os efeitos sonoros da pasta assets/sons
    def _carregar_sons(self):
        sons = {}
        if not pygame.mixer.get_init():
            return sons
        for nome, chave in CHAVE_ASSET.items():
            caminho_rel = SONS_COLETAVEIS.get(chave, "")
            caminho = self.raiz / caminho_rel if caminho_rel else None
            if caminho and caminho.exists():
                sons[nome] = pygame.mixer.Sound(str(caminho))
        return sons