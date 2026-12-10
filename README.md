# Verbum Caninum

> Jogo 2D de ação e sobrevivência no estilo *bullet hell*, desenvolvido em Python para a disciplina de Introdução à Programação do Centro de Informática da UFPE.

## Índice

- [Sobre o jogo](#sobre-o-jogo)
- [Como jogar](#como-jogar)
- [Equipe e divisão de trabalho](#equipe)
- [Arquitetura do projeto](#arquitetura)
- [Capturas de tela](#capturas)
- [Ferramentas e bibliotecas](#ferramentas)
- [Conceitos da disciplina aplicados no projeto](#conceitos)
- [Desafios, erros e lições aprendidas](#desafios)
- [Instalação e execução](#instalacao)

<a name="sobre-o-jogo"></a>
## 📋 Sobre o jogo

Em um futuro distópico, a quebra dos protocolos de criptografia deixa a humanidade à mercê de malwares, ransomwares e trojans. Os Pergaminhos Criptográficos guardam o conhecimento necessário para restabelecer a segurança dos sistemas. Para recuperá-los, Byte precisa sobreviver às hordas de malwares e enfrentar Phisher, Ransom e seu arquirrival Troia.

O jogador controla Byte em uma arena com obstáculos, desvia dos ataques e dispara na direção do cursor. Os abates rendem pontos que liberam os confrontos com os chefes. **A vitória acontece quando Byte recolhe os três Pergaminhos Criptográficos.**

<a name="como-jogar"></a>
## 🎮 Como jogar

No menu inicial, selecione **Jogar** para abrir a apresentação da missão. Pressione **Enter** ou clique em **Começar missão** para entrar na arena. Em **Opções**, é possível ajustar o volume, consultar os controles e ativar o modo de teste, que acelera o aparecimento de inimigos comuns.

| Controle | Ação |
| --- | --- |
| `W`, `A`, `S`, `D` | Mover Byte |
| Mouse | Mirar |
| Clique esquerdo na arena ou `Espaço` | Atirar |
| `H` | Recolher ou expandir o painel de controles |
| `R` | Reiniciar a partida |
| `Esc` | Voltar ao menu durante a introdução ou a partida |
| `F11` | Alternar o modo de tela cheia |

Byte começa com **100 pontos de vida**. O contato com um inimigo comum causa **20 pontos de dano**, seguido de **1 segundo de invulnerabilidade**. A partida termina em derrota quando a vida chega a zero.

### 🪙 Coletáveis

| Coletável | Como aparece | Efeito |
| --- | --- | --- |
| **Pergaminho Criptográfico** | Cada um dos três chefes deixa um pergaminho ao ser derrotado. | Cada pergaminho coletado conta para o objetivo de vencer a partida. |
| **Turbo** | Aparece a cada 20 abates acumulados na partida. | Aumenta em 50% a velocidade de Byte, a velocidade dos projéteis e a cadência dos disparos por 6 segundos. |
| **Cura** | Aparece a cada 10 abates acumulados na partida. | Recupera 20 pontos de vida, até o limite de 100. |

Para recolher um item, basta encostar nele. O HUD exibe a pontuação, a vida de Byte e um contador para cada tipo de coletável.

<a name="equipe"></a>
## 👥 Equipe e divisão de trabalho

| Integrante | Login do CIn | GitHub | Responsabilidade principal |
| --- | --- | --- | --- |
| Celso Ricardo de Sousa Filho | `crsf` | [@crsf005](https://github.com/crsf005) | Lógica dos coletáveis |
| Daniel Mesel Kaufman | `dmk` | [@danielkaufman-CIn](https://github.com/danielkaufman-CIn) | Lógica dos coletáveis |
| Darllan Walace da Silva Filho | `dwsf` | [@Darllan-dwsf](https://github.com/Darllan-dwsf) | Interface, incluindo HUD, menu e mapa |
| Mateus Albuquerque de Oliveira | `mao2` | [@terrenyyy](https://github.com/terrenyyy) | Inimigos e personagem jogável |
| Pedro Victor Primo de Oliveira | `pvpo` | [@PedroVictorPrimo](https://github.com/PedroVictorPrimo) | Inimigos e personagem jogável |
| Rafael Andrade da Silva | `ras18` | [@ras18-tech](https://github.com/ras18-tech)/[@HaroldoOTigre](https://github.com/HaroldoOTigre) | Interface, incluindo HUD, menu e mapa |
| Tiago Severino da Silva | `tss7` | [@tiagosevsilva7](https://github.com/tiagosevsilva7) | Demonstração inicial, trilhas e efeitos sonoros |

Todos os integrantes participaram da integração geral do código.

<a name="arquitetura"></a>
## 🏗️ Arquitetura do projeto

```text
Verbum-Caninum/
├── assets/                 Recursos visuais, trilhas e efeitos sonoros
│   ├── chefes/sprites/     Sprites dos chefes, ataques e recompensas
│   ├── hud/               Moldura do HUD
│   ├── imagens/           Sprites de Byte, dos malwares e dos coletáveis
│   ├── mapas/             Imagem da arena
│   ├── menu/              Fundo, título e botões do menu
│   ├── músicas/           Trilhas do menu e da batalha
│   └── sons/              Efeitos de interface e gameplay
├── classes/                Entidades e regras da partida
│   ├── chefes/             Classes base, chefes, ataques e constantes de combate
│   ├── arena.py            Área jogável, obstáculos e colisões com o mapa
│   ├── coletaveis.py       Geração, coleta e contagem de itens
│   ├── inimigos.py         Rotas, surgimento de malwares e progressão dos chefes
│   └── player.py           Movimento, tiros, vida e efeitos em Byte
├── demo_base/
│   └── demo.py             Protótipo inicial de movimentação e coleta
├── interface/
│   ├── hud.py              Controles, placar, vida e derrota
│   ├── hud_chefes.py       Vida dos chefes, recompensas e vitória
│   ├── introducao.py       História, regras e início da missão
│   ├── menu.py             Menu inicial
│   ├── opcoes.py           Volume, modo de teste e tutorial
│   └── tela.py             Janela, escala e coordenadas do mouse
├── utils/                  Carregamento de sprites, trilhas e efeitos sonoros
├── configuracoes.py        Volume e modo de teste
├── constantes.py           Dimensões, caminhos e parâmetros da partida
├── main.py                 Ponto de entrada e coordenação da partida
```

- **Fluxo da aplicação.** [`main.py`](main.py) inicia o Pygame, recebe os eventos e coordena a navegação entre menu, opções, introdução e partida. A classe `Partida` instancia os componentes, atualiza o jogo a cada quadro, registra abates e determina quando exibir a vitória ou a derrota.
- **Regras da partida.** [`classes/`](classes) concentra o mapa e as colisões, a movimentação e os disparos de Byte, os inimigos e os coletáveis. [`classes/chefes/`](classes/chefes) reúne o comportamento compartilhado dos chefes e os ataques específicos de Phisher, Ransom e Troia. Quando um inimigo é derrotado, `Partida` registra o abate e repassa a posição e a eventual recompensa ao gerenciador de coletáveis.
- **Apresentação.** [`interface/`](interface) reúne as telas e os painéis. `TelaJogo` renderiza o jogo em uma superfície lógica de 1920 × 1080, ajusta a imagem ao tamanho da janela e converte a posição do mouse para as coordenadas do jogo.
- **Recursos e parâmetros.** [`utils/`](utils) concentra o carregamento de quadros de animação e a reprodução de áudio a partir de [`assets/`](assets). [`constantes.py`](constantes.py) reúne parâmetros fixos da partida, enquanto [`configuracoes.py`](configuracoes.py) mantém as opções alteradas durante a execução.

<a name="capturas"></a>
## 📸 Capturas de tela

### Menu inicial

![Menu inicial de Verbum Caninum](screenshots/menu-inicial.jpeg) 

### Opções do menu inicial

![Opções do menu inicial, com volume e modo de teste](screenshots/opcoes.jpeg) 

### Tela de apresentação da história

![Apresentação da missão de Byte, com a história e as regras da partida](screenshots/apresentacao.jpeg) 

### Jogo rodando

![Byte na arena durante uma partida, com o HUD em exibição](screenshots/partida1.jpeg) 
![Jogo rodando](screenshots/partida2.jpeg)
![Jogo rodando](screenshots/partida3.jpeg)
![Jogo rodando](screenshots/partida4.jpeg)
![Jogo rodando](screenshots/partida5.jpeg)

### Tela de derrota

![Tela de derrota após a vida de Byte chegar a zero](screenshots/derrota.jpeg) 

### Tela de vitória

![Tela de vitória após a coleta dos três Pergaminhos Criptográficos](screenshots/vitoria.jpeg) 

<a name="ferramentas"></a>
## 🛠️ Ferramentas e bibliotecas

| Tecnologia | Uso e justificativa |
| --- | --- |
| **Python** | Linguagem usada em todo o jogo. As classes e os módulos permitiram aplicar orientação a objetos e distribuir a implementação por responsabilidades. |
| **Pygame** | Biblioteca usada para janela, eventos de teclado e mouse, desenho 2D, áudio, temporização, vetores e colisões. Reúne em uma API os recursos necessários para executar o jogo. |
| **`random`** | Varia as posições de surgimento e as velocidades dos malwares, além de parâmetros de ataques dos chefes. |
| **`math`** | Fornece funções para calcular ângulos, padrões de ataque e o número de passos de colisão dos tiros. |
| **`pathlib`** | Compõe os caminhos dos recursos a partir dos arquivos do projeto, com suporte aos separadores de caminho de cada sistema. |
| **`collections.deque`** | Implementa a fila da busca em largura que calcula as rotas dos malwares pela arena. |
| **`dataclasses`** | Estrutura os dados de um acerto dos chefes em `Acerto`, com dano, duração da trava e origem. |
| **Git e GitHub** | Registram o histórico de alterações e permitem que a equipe desenvolva, revise e integre mudanças em um repositório compartilhado. |

<a name="conceitos"></a>
## 🎓 Conceitos da disciplina aplicados no projeto

| Conceito | Aplicação no código |
| --- | --- |
| **Classes e objetos** | `Player`, `Tiro` e `Malware` representam entidades com posição e comportamento próprios. Cada projétil mantém sua velocidade e sua caixa de colisão em [`classes/player.py`](classes/player.py). |
| **Encapsulamento e modularização** | `Partida` coordena o jogo por métodos como `Player.atualizar()` e `Coletaveis.atualizar()`. Cada classe concentra os detalhes de sua responsabilidade. Valores compartilhados, como vida e velocidades, ficam em [`constantes.py`](constantes.py). |
| **Herança e polimorfismo** | `Phisher`, `Ransom` e `Troia` derivam de `Chefe` e implementam movimentos e ataques próprios. `Inimigos` usa os mesmos métodos de atualização e desenho para os três chefes. A base comum fica em [`classes/chefes/base.py`](classes/chefes/base.py). |
| **Associação entre objetos** | `Coletaveis` mantém uma referência à `Arena` para localizar posições válidas. Ao detectar contato com Byte, aplica o efeito por meio de métodos públicos, como `jogador.curar()`, em [`classes/coletaveis.py`](classes/coletaveis.py). |
| **Listas, dicionários, conjuntos e filas** | Listas guardam tiros e quadros de animação. Dicionários associam tipos de item às quantidades coletadas. Em [`classes/inimigos.py`](classes/inimigos.py), um conjunto representa as células livres e uma fila organiza a busca em largura. |
| **Máquina de estados** | [`main.py`](main.py) escolhe quais eventos processar e o que desenhar de acordo com o estado atual, como menu, opções, introdução ou partida. Os chefes também usam estados para controlar entrada, combate e morte. |
| **Vetores, coordenadas e colisões** | A direção de movimento de Byte é normalizada para manter a mesma velocidade na diagonal. Os tiros seguem um vetor calculado entre Byte e a mira, e a arena verifica o deslocamento em cada eixo para permitir que o jogador deslize junto às paredes. |

<a name="desafios"></a>
## 🧩 Desafios, erros e lições aprendidas

### Maior erro e como lidamos com ele

Nosso maior erro foi desenvolver as partes em paralelo sem combinar a ordem das entregas, os pontos em que os módulos precisariam se comunicar e os momentos de integração. Assim, tarefas que dependiam de componentes ainda em desenvolvimento acabavam exigindo ajustes quando juntávamos o código.

Reorganizamos o cronograma por **prioridade e dependência entre tarefas**. Na base, colocamos os recursos que sustentavam a primeira versão jogável, como a arena, o movimento e as colisões. A partir dessa base, planejamos a integração de inimigos, tiros, coletáveis e contadores. Os chefes, as telas de resultado e os ajustes de apresentação puderam evoluir em cima desse fluxo. Essa organização permitiu que as frentes avançassem em paralelo com pontos de integração definidos.

### Maior desafio e como lidamos com ele

O maior desafio técnico foi fazer combate, coleta e interface compartilharem o mesmo estado da partida. A derrota de um chefe precisa gerar um pergaminho em uma posição válida, atualizar o contador quando Byte o recolhe e liberar a próxima etapa. Depois da terceira coleta, o mesmo fluxo deve acionar a tela de vitória.

Resolvemos essa integração concentrando a coordenação em `Partida`. O módulo de inimigos registra os abates, o de coletáveis decide quais itens aparecem e o HUD recebe os valores atualizados para exibição. A arena concentra a validação de posições, usada tanto para verificar o deslocamento quanto para posicionar itens.

### Lições aprendidas

- **Coordenar responsabilidades e prazos.** Definir responsáveis, dependências e marcos de integração ajuda a distribuir o trabalho no tempo e dá visibilidade às tarefas que bloqueiam outras frentes.
- **Usar o controle de versão como parte da colaboração.** Branches por tarefa e commits pequenos e focados facilitam a revisão, a resolução de conflitos e a identificação da alteração que causou um problema.
- **Modularizar e refatorar ao longo do desenvolvimento.** Isolar as regras de colisão na arena, a lógica de combate nas entidades e a exibição no HUD facilita a depuração e torna explícito o que cada módulo precisa dos demais.
- **Centralizar os parâmetros compartilhados.** Quando a tela de introdução usa as mesmas constantes da partida, alterações na vida, no dano ou nos coletáveis aparecem nas instruções do jogo.
- **Aplicar geometria ao comportamento do jogo.** Trabalhar com normalização de vetores, distâncias e caixas de colisão ajudou a manter a velocidade diagonal, alinhar a mira e evitar itens dentro de obstáculos.

<a name="instalacao"></a>
## 🚀 Instalação e execução

Instale o **Python 3.12** com `pip`. Use um ambiente com interface gráfica para abrir a janela do jogo. O Git é necessário apenas para a opção de clonagem. [Download do Python](https://www.python.org/downloads/) · [Download do Git](https://git-scm.com/downloads) · [Pygame no PyPI](https://pypi.org/project/pygame/2.6.1/)

### 1. Obter o código

**Com Git**, abra o terminal e execute:

```sh
git clone --branch main https://github.com/tiagosevsilva7/Verbum-Caninum.git
cd Verbum-Caninum
```

**Sem Git**, abra o [repositório do projeto](https://github.com/tiagosevsilva7/Verbum-Caninum), selecione a branch `main`, escolha **Code → Download ZIP** e extraia o conteúdo. Abra o terminal na pasta extraída que contém `main.py` e `assets/`.

### 2. Instalar o Pygame e iniciar o jogo

**Windows — PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install pygame==2.6.1
.\.venv\Scripts\python.exe main.py
```

**Linux e macOS — Terminal**

```sh
python3.12 -m venv .venv
./.venv/bin/python -m pip install pygame==2.6.1
./.venv/bin/python main.py
```
