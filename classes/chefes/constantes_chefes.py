"""
Todos os números ajustáveis dos chefões ficam aqui, para o grupo balancear
o jogo sem precisar mexer na lógica dos ataques.

Unidades: pixels, segundos, pixels/segundo. A tela lógica do jogo é 1920x1080.
"""

# --- Quando cada chefe aparece (pontuação do Byte) ----------------------------
# Phisher, Ransom, Tróia
PONTOS_PARA_APARECER = (500, 1500, 3000)

# --- Vida (quantos "pontos de dano" cada chefe aguenta) -------------------------
# Ajuste de acordo com o dano e a cadência dos tiros do Byte.
VIDA_PHISHER = 240
VIDA_RANSOM = 420
VIDA_TROIA = 720            # metade da vida (360) = momento em que vira dragão

# --- Dano que o Byte leva -----------------------------------------------------
DANO_CONTATO = 1            # encostar no corpo do chefe
INTERVALO_CONTATO = 1.0     # s entre danos por contato

# --- Geral --------------------------------------------------------------------
TEMPO_ENTRADA = 2.2         # s que o chefe leva para entrar na arena (invulnerável)
TEMPO_MORTE = 2.4           # s da animação de derrota
INTERVALO_ATAQUES_FASE1 = 1.5
INTERVALO_ATAQUES_FASE2 = 0.9

# --- Phisher ------------------------------------------------------------------
ISCAS_FASE1 = 6             # anzóis por ataque
ISCAS_FASE2 = 9
ISCA_AVISO = 1.0            # s de aviso piscando no chão antes do anzol cair
ISCA_VELOCIDADE = 1200
EMAILS_FASE1 = 3
EMAILS_FASE2 = 5
EMAIL_VELOCIDADE = 250
EMAIL_TEMPO_PERSEGUINDO = 2.6
EMAIL_RAIO_EXPLOSAO = 95

# --- Ransom -------------------------------------------------------------------
RAIO_TIROS_FASE1 = 3
RAIO_TIROS_FASE2 = 5
RAIO_TEMPO_MIRA = 1.0       # s mirando (a linha fina avisa onde vai bater)
RAIO_TEMPO_DISPARO = 0.4
RAIO_LARGURA = 46
RAIO_TRAVA_MS = 1000        # tempo que os controles do Byte ficam travados ao ser atingido
BOT_VELOCIDADE = 235

# --- Tróia --------------------------------------------------------------------
SOLDADOS_QUANTIDADE = 4
SOLDADO_VIDA = 4
SOLDADO_VELOCIDADE = 135
LEQUE_BITS = 7              # bits por rajada
LEQUE_RAJADAS = 3
BIT_VELOCIDADE_CAVALO = 400
SOPRO_DURACAO = 2.4
SOPRO_VELOCIDADE = 410
INVESTIDA_VELOCIDADE = 1250
INVESTIDA_DANO = 2
TRANSFORMACAO_TEMPO = 3.2   # s do cavalo virando dragão (invulnerável)
