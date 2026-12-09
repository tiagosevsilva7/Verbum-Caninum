"""
Arena de teste dos chefões. Rode na raiz do projeto:

    python teste_chefes.py          (começa com o Phisher)
    python teste_chefes.py 3        (começa direto no Tróia)

Reaproveita o mapa, o movimento do Byte (mover) e o HUD do main.py. Como o jogo
principal ainda não tem tiro nem vida, esta cena traz versões SÓ DE TESTE deles.

Controles
    W A S D ........ mover o Byte
    mouse / ESPAÇO . mirar e atirar (clique esquerdo também atira)
    1 / 2 / 3 ...... chama o Phisher / Ransom / Tróia agora
    P .............. +500 pontos (os chefes aparecem sozinhos pela pontuação)
    K .............. tira muita vida do chefe (para ver o final / a transformação)
    G .............. liga/desliga modo invencível
    R .............. reinicia      ESC .. sai      F11 .. tela cheia
"""
import math
import os
import sys
from pathlib import Path

# Garante que o script funciona mesmo com duplo clique: roda sempre a partir da pasta do projeto.
RAIZ = Path(__file__).resolve().parent
os.chdir(RAIZ)
sys.path.insert(0, str(RAIZ))


def _pausar_e_sair(mensagem):
    """Mostra a mensagem e segura o terminal aberto para dar tempo de ler."""
    print("\n" + "=" * 60)
    print(mensagem)
    print("=" * 60)
    try:
        input("\nPressione ENTER para fechar...")
    except EOFError:
        pass
    sys.exit(1)


# Confere se o script está dentro da pasta do projeto (precisa de main.py, classes/chefes e assets/chefes)
_faltando = [nome for nome in ("main.py", "classes/chefes", "assets/chefes", "assets/mapas")
             if not (RAIZ / nome).exists()]
if _faltando:
    _pausar_e_sair("Este arquivo precisa ficar DENTRO da pasta do projeto (a pasta do main.py).\n"
                   "Pasta onde ele esta agora:\n    " + str(RAIZ) + "\n"
                   "Nao encontrei la: " + ", ".join(_faltando) + "\n\n"
                   "O que fazer: extraia o chefes_verbum_caninum.zip para a pasta do projeto\n"
                   "(onde esta o main.py), aceitando mesclar as pastas, e rode de la.")

try:
    import pygame
except ModuleNotFoundError:
    _pausar_e_sair("O pygame nao esta instalado neste Python.\n"
                   "Abra um terminal e rode:   pip install pygame\n"
                   "Depois rode de novo:       python teste_chefes.py")

import main as jogo
from classes.chefes import GerenciadorChefes
from configuracoes import config
from interface.hud import HUD
from interface.hud_chefes import HUDChefes
from interface.tela import TelaJogo

# Onde os chefes passeiam e atacam: o piso do mapa (em coordenadas de tela)
AREA_COMBATE = pygame.Rect(210, jogo.arena.top + 125, 1450, 770)

# --- só para teste (o jogo real terá o seu próprio tiro e a sua própria vida) ---
VIDAS_BYTE = 5
DANO_TIRO = 1
INTERVALO_TIRO = 0.09
VELOCIDADE_TIRO = 1100


class CenaTeste:
    def __init__(self, mapa):
        self.mapa = mapa
        self.hud = HUD(jogo.largura)
        self.hud_chefes = HUDChefes(jogo.largura, jogo.altura, jogo.arena)
        self.chefes = GerenciadorChefes(
            jogo.arena, AREA_COMBATE,
            posicao_valida=lambda r: jogo.dentro_do_piso(r) and r.collidelist(jogo.obstaculos) == -1,
            volume=lambda: config.volume)
        self.invencivel = False
        self.reiniciar()

    def reiniciar(self):
        self.jogador = pygame.Rect(0, 0, jogo.tamanho_jogador, jogo.tamanho_jogador)
        self.jogador.center = (jogo.arena.centerx, jogo.arena.bottom - 150)
        self.posicao = pygame.Vector2(self.jogador.topleft)
        self.vidas = VIDAS_BYTE
        self.imune = 0.0
        self.travado = 0.0
        self.tiros = []
        self.cadencia = 0.0
        self.pontos = 0
        self.tempo_vitoria = 0.0
        self.chefes.reiniciar()

    @property
    def morto(self):
        return self.vidas <= 0

    def atualizar(self, dt, dx, dy, mira, atirando):
        self.hud_chefes.atualizar(dt, self.chefes.chefe)
        if self.chefes.vitoria:
            self.tempo_vitoria += dt
        if self.morto or self.chefes.vitoria:
            self.chefes.atualizar(dt, self.jogador, self.pontos)
            return

        self.imune = max(0.0, self.imune - dt)
        self.travado = max(0.0, self.travado - dt)
        if self.travado > 0:
            dx = dy = 0
        jogo.mover(self.jogador, self.posicao, dx, dy)

        # tiros do Byte (teste)
        self.cadencia -= dt
        if atirando and self.cadencia <= 0:
            direcao = pygame.Vector2(mira) - pygame.Vector2(self.jogador.center)
            if direcao.length_squared() > 0:
                self.tiros.append([pygame.Vector2(self.jogador.center), direcao.normalize() * VELOCIDADE_TIRO])
                self.cadencia = INTERVALO_TIRO
        for tiro in self.tiros[:]:
            tiro[0] += tiro[1] * dt
            caixa = pygame.Rect(0, 0, 16, 16)
            caixa.center = tiro[0]
            if not jogo.arena.collidepoint(tiro[0]) or caixa.collidelist(jogo.obstaculos) != -1:
                self.tiros.remove(tiro)
            elif self.chefes.receber_tiro(caixa, DANO_TIRO):
                self.tiros.remove(tiro)
                self.pontos += 2

        # chefes
        for acerto in self.chefes.atualizar(dt, self.jogador, self.pontos):
            if self.imune <= 0 and not self.invencivel:
                self.vidas -= acerto.dano
                self.imune = 1.0
            if acerto.trava_ms:
                self.travado = acerto.trava_ms / 1000

    def desenhar(self, tela, pos_mouse):
        tela.fill((9, 15, 32))
        tela.blit(self.mapa, jogo.arena.topleft)
        pygame.draw.line(tela, (33, 58, 84), (0, jogo.arena.top - 1), (jogo.largura - 1, jogo.arena.top - 1))

        self.chefes.desenhar(tela)
        for pos, _ in self.tiros:
            pygame.draw.circle(tela, (120, 255, 240), pos, 8)
            pygame.draw.circle(tela, (255, 255, 255), pos, 4)

        if not (self.imune > 0 and int(self.imune * 14) % 2):
            cor = (120, 130, 255) if self.travado > 0 else (251, 83, 100)
            pygame.draw.rect(tela, cor, self.jogador)
        if self.travado > 0:
            texto = pygame.font.Font(None, 28).render("TRAVADO!", True, (255, 240, 120))
            tela.blit(texto, texto.get_rect(midbottom=(self.jogador.centerx, self.jogador.top - 6)))

        self.hud.desenhar(tela, self.pontos, dict.fromkeys(jogo.tipos_coletaveis, 0),
                          jogo.tipos_coletaveis, pos_mouse)
        self.hud_chefes.desenhar_alerta(tela, self.chefes.chefe)
        self.hud_chefes.desenhar_barra(tela, self.chefes.chefe)
        self.hud_chefes.desenhar_itens(tela, self.chefes.coletados)
        self._desenhar_vidas(tela)
        self._desenhar_ajuda(tela)

        if (self.chefes.chefe is None and not self.chefes.itens and not self.chefes.vitoria
                and not self.morto):
            dica = pygame.font.Font(None, 64).render(
                "Aperte 1, 2 ou 3 para chamar um chefe  (ou P para ganhar pontos)", True, (255, 240, 140))
            fundo = pygame.Surface((dica.get_width() + 60, 90), pygame.SRCALPHA)
            fundo.fill((0, 0, 0, 170))
            centro = (jogo.largura // 2, jogo.arena.centery)
            tela.blit(fundo, fundo.get_rect(center=centro))
            tela.blit(dica, dica.get_rect(center=centro))
        if self.morto:
            self._mensagem(tela, "GAME OVER", "R para tentar de novo")
        if self.chefes.vitoria:
            self.hud_chefes.desenhar_vitoria(tela, self.tempo_vitoria)

    def _desenhar_vidas(self, tela):
        for i in range(VIDAS_BYTE):
            x, y = jogo.arena.right - 40 - i * 44, jogo.arena.top + 30
            cor = (255, 70, 100) if i < self.vidas else (60, 40, 70)
            pygame.draw.circle(tela, cor, (x - 8, y - 4), 10)
            pygame.draw.circle(tela, cor, (x + 8, y - 4), 10)
            pygame.draw.polygon(tela, cor, [(x - 18, y), (x + 18, y), (x, y + 22)])

    def _desenhar_ajuda(self, tela):
        linhas = ["1/2/3 chefe   P +500 pts   K dano no chefe   G invencivel" + (" (LIGADO)" if self.invencivel else ""),
                  "WASD mover   mouse+ESPACO atirar   R reiniciar   ESC sair"]
        fonte = pygame.font.Font(None, 24)
        for i, linha in enumerate(linhas):
            t = fonte.render(linha, True, (170, 190, 230))
            tela.blit(t, (22, jogo.arena.top + 10 + i * 24))

    def _mensagem(self, tela, titulo, subtitulo):
        cobertura = pygame.Surface((jogo.largura, 260), pygame.SRCALPHA)
        cobertura.fill((0, 0, 0, 170))
        tela.blit(cobertura, (0, jogo.altura // 2 - 130))
        t = pygame.font.Font(None, 160).render(titulo, True, (255, 80, 100))
        s = pygame.font.Font(None, 48).render(subtitulo, True, (255, 255, 255))
        tela.blit(t, t.get_rect(center=(jogo.largura // 2, jogo.altura // 2 - 30)))
        tela.blit(s, s.get_rect(center=(jogo.largura // 2, jogo.altura // 2 + 60)))

    # --- atalhos de teste ---------------------------------------------------------
    def tecla(self, tecla):
        if tecla == pygame.K_r:
            self.reiniciar()
        elif tecla in (pygame.K_1, pygame.K_2, pygame.K_3) and not self.chefes.vitoria:
            self.chefes.invocar(tecla - pygame.K_1)
        elif tecla == pygame.K_p:
            self.pontos += 500
        elif tecla == pygame.K_g:
            self.invencivel = not self.invencivel
        elif tecla == pygame.K_k and self.chefes.chefe is not None:
            chefe = self.chefes.chefe
            alvo = chefe.vida_max * (0.52 if chefe.nome == "TRÓIA" and chefe.forma == "cavalo" else 0.0)
            chefe.receber_tiro(chefe.hitbox(), max(1, int(chefe.vida - alvo)) if alvo else chefe.vida)
        elif tecla == pygame.K_RETURN and self.chefes.vitoria:
            self.reiniciar()


def executar():
    pygame.init()
    config.definir_volume(config.volume)
    video = TelaJogo((jogo.largura, jogo.altura), resolucao_preferida=(jogo.largura, jogo.altura))
    pygame.display.set_caption("Verbum Caninum - teste dos chefoes")
    tela = video.superficie
    mapa = pygame.image.load(Path(__file__).resolve().parent / "assets" / "mapas" / "arena_cidade_neon.png").convert()
    pygame.draw.lines(mapa, (67, 92, 135), True, jogo.contorno_piso, 2)
    cena = CenaTeste(mapa)
    # python teste_chefes.py 2   -> já começa com o Ransom (1 = Phisher, 2 = Ransom, 3 = Tróia)
    inicial = 1
    if len(sys.argv) > 1 and sys.argv[1] in ("1", "2", "3"):
        inicial = int(sys.argv[1])
    cena.chefes.invocar(inicial - 1)
    relogio = pygame.time.Clock()
    rodando = True
    while rodando:
        dt = min(relogio.tick(60) / 1000, 0.05)
        for evento in video.eventos():
            if evento.type == pygame.QUIT or (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE):
                rodando = False
            elif evento.type == pygame.KEYDOWN:
                cena.tecla(evento.key)
        teclas = pygame.key.get_pressed()
        botoes = pygame.mouse.get_pressed()
        pos_mouse = video.posicao_logica(pygame.mouse.get_pos())
        cena.atualizar(dt, teclas[pygame.K_d] - teclas[pygame.K_a], teclas[pygame.K_s] - teclas[pygame.K_w],
                       pos_mouse, teclas[pygame.K_SPACE] or botoes[0])
        cena.desenhar(tela, pos_mouse)
        video.apresentar()
    pygame.quit()


if __name__ == "__main__":
    try:
        executar()
    except Exception:
        import traceback
        _pausar_e_sair("ERRO ao executar o teste (copie o texto abaixo e mande para quem esta ajudando):\n\n"
                       + traceback.format_exc())
