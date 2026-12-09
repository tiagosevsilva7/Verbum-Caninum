# Chefões do Verbum Caninum

Três chefões de cibersegurança. Cada um solta um item; com os 3 itens o Byte ativa o **Sistema Seguro** e o jogo acaba.

| # | Chefe | Tema | Ataques | Drop | Música |
|---|-------|------|---------|------|--------|
| 1 | **Phisher**, o Anzol Falso | phishing | Chuva de iscas · E-mails teleguiados | Senha Forte | `phisher.wav` |
| 2 | **Ransom**, o Cadeado Sequestrador | ransomware / DDoS | Raio de criptografia (trava os controles 1 s) · Botnet | Firewall | `ransom.wav` |
| 3 | **Tróia**, o Dragão Trojan | cavalo de Tróia | **Cavalo:** Soldados-vírus · Leque de bits → **Dragão (50% de vida):** Sopro de bits · Investida | Antivírus | `troia_cavalo.wav` e `troia_dragao.wav` |

Todos ficam mais rápidos/maiores abaixo de 50% de vida (o Tróia se transforma).

## Testar sem mexer no jogo

```
python teste_chefes.py
```

`1`/`2`/`3` chamam cada chefe, `P` dá +500 pontos, `K` tira muita vida, `G` modo invencível, `R` reinicia.
O tiro e a vida do Byte nessa cena são **só de teste** (o jogo principal ainda não tem).

## Como ligar no `main.py`

Tudo passa por um objeto: `GerenciadorChefes`.

```python
from classes.chefes import GerenciadorChefes
from interface.hud_chefes import HUDChefes

# Onde os chefes passeiam/atacam (o piso do mapa)
AREA_COMBATE = pygame.Rect(210, arena.top + 125, 1450, 770)

# em jogar(), junto do hud = HUD(largura):
chefes = GerenciadorChefes(
    arena, AREA_COMBATE,
    posicao_valida=lambda r: dentro_do_piso(r) and r.collidelist(obstaculos) == -1,
    volume=lambda: config.volume)
hud_chefes = HUDChefes(largura, altura, arena)

# em comecar_partida() / tecla R:
chefes.reiniciar()
```

A cada frame, dentro de `estado == "jogando"`:

```python
dt = min(relogio.get_time() / 1000, 0.05)

# 1) atualizar os chefes (devolve os danos que o Byte levou)
for acerto in chefes.atualizar(dt, jogador, placar):
    vida_do_byte -= acerto.dano                 # use o sistema de vida do grupo
    if acerto.trava_ms:                         # só o Raio do Ransom usa isto
        travado_ate = agora + acerto.trava_ms   # ignore dx/dy até esse momento

# 2) para CADA tiro do Byte:
if chefes.receber_tiro(retangulo_do_tiro, dano_do_tiro):
    remover_tiro()                              # o tiro acertou o chefe (ou um soldado-vírus)

# 3) enquanto houver chefe, pause o spawn de inimigos comuns
if not chefes.em_luta:
    ...spawn normal...

# 4) desenho (depois do mapa, antes do Byte)
chefes.desenhar(tela)
# ...e depois do hud.desenhar(...):
hud_chefes.atualizar(dt, chefes.chefe)
hud_chefes.desenhar_alerta(tela, chefes.chefe)
hud_chefes.desenhar_barra(tela, chefes.chefe)
hud_chefes.desenhar_itens(tela, chefes.coletados)

# 5) fim do jogo
if chefes.vitoria:
    tempo_vitoria += dt
    hud_chefes.desenhar_vitoria(tela, tempo_vitoria)   # ENTER volta ao menu
```

Os chefes aparecem sozinhos pela pontuação (`PONTOS_PARA_APARECER`). A música troca sozinha
(o Tróia muda de música quando vira dragão) e para quando o chefe morre.

## Balanceamento

Tudo está em `classes/chefes/constantes_chefes.py`: vida, pontos para aparecer, quantidade de anzóis,
velocidade dos projéteis etc. Ajuste a **vida** conforme o dano e a cadência dos tiros do Byte.

## Estrutura

```
classes/chefes/
  base.py                 Chefe, Ataque, Projetil, Acerto, ItemChefe (peças comuns)
  phisher.py ransom.py troia.py
  gerenciador.py          GerenciadorChefes (o que o main usa)
  constantes_chefes.py    números ajustáveis
interface/hud_chefes.py   barra de vida, alerta, slots de itens, tela de vitória
assets/chefes/sprites/    PNGs (sheets horizontais de animação)
assets/chefes/musica/     WAVs em loop
utils/gerar_sprites_chefes.py   regenera os sprites   (precisa de pygame)
utils/gerar_musicas_chefes.py   regenera as músicas   (precisa de numpy)
teste_chefes.py           arena de teste
```

### Como o código se organiza (para explicar no trabalho)

- `Chefe` é a **classe base**; `Phisher`, `Ransom` e `Troia` **herdam** dela e só definem o que é diferente
  (sprites, movimento, qual ataque vem a seguir).
- Cada padrão de ataque é uma **classe** que herda de `Ataque` (`ChuvaDeIscas`, `RaioDeCriptografia`, `Investida`...).
  O chefe só escolhe o próximo ataque; o ataque cuida dos próprios projéteis e avisos.
- Todo ataque tem **aviso antes do dano** (coluna piscando, linha de mira, faixa no chão), para o jogo ser justo.
