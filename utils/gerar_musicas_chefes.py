"""
Sintetiza as músicas (chiptune) dos chefões e salva em assets/chefes/musica/*.wav

  phisher.wav       -> leve, travessa, em tom maior (150 BPM)
  ransom.wav        -> tensa e industrial, em Ré menor frígio (118 BPM)
  troia_cavalo.wav  -> épica, com baixo em galope, em Lá menor (138 BPM)
  troia_dragao.wav  -> versão acelerada e agressiva para a fase do dragão (172 BPM)

Rodar (na raiz do projeto, precisa de numpy):
    python utils/gerar_musicas_chefes.py

Todas as faixas têm um número exato de compassos, então tocam em loop sem "buraco".
"""
import wave
from pathlib import Path

import numpy as np

SR = 22050
PASTA_SAIDA = Path(__file__).resolve().parents[1] / "assets" / "chefes" / "musica"

NOTAS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def m(nome):
    """'A4' -> 69, 'C#5' -> 73, 'Bb3' -> 58 (número MIDI)."""
    letra, resto = nome[0], nome[1:]
    alteracao = 0
    if resto and resto[0] == "#":
        alteracao, resto = 1, resto[1:]
    elif resto and resto[0] == "b":
        alteracao, resto = -1, resto[1:]
    return 12 * (int(resto) + 1) + NOTAS[letra] + alteracao


def freq(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


ACORDES = {"m": (0, 3, 7), "M": (0, 4, 7), "dim": (0, 3, 6), "7": (0, 4, 7, 10)}


def acorde(raiz, qualidade="m"):
    """('A3','m') -> [57, 60, 64]"""
    return [m(raiz) + i for i in ACORDES[qualidade]]


# ----------------------------------------------------------------------------
# Timbres
# ----------------------------------------------------------------------------
def _fase(f, n, vibrato=0.0):
    t = np.arange(n) / SR
    fase = f * t
    if vibrato:
        fase = fase + vibrato * np.sin(2 * np.pi * 5.5 * t) / (2 * np.pi * 5.5) * f / 40
    return fase


def onda(tipo, f, n, duty=0.5, vibrato=0.0):
    fase = _fase(f, n, vibrato) % 1.0
    if tipo == "quad":
        return np.where(fase < duty, 1.0, -1.0)
    if tipo == "tri":
        return 4 * np.abs(fase - 0.5) - 1
    if tipo == "serra":
        return 2 * fase - 1
    raise ValueError(tipo)


def envelope(n, decaimento=0.0, ataque=0.004, relaxa=0.02):
    t = np.arange(n) / SR
    env = np.exp(-decaimento * t)
    a = max(1, min(int(ataque * SR), n // 3))
    r = max(1, min(int(relaxa * SR), n // 2))
    env[:a] *= np.linspace(0, 1, a)
    env[-r:] *= np.linspace(1, 0, r)
    return env


def som_bumbo(n):
    t = np.arange(n) / SR
    fase = 2 * np.pi * (46 * t + (160 - 46) / 28 * (1 - np.exp(-28 * t)))
    return np.sin(fase) * np.exp(-t * 9) * 1.2


def som_caixa(n, rng):
    t = np.arange(n) / SR
    ruido = rng.uniform(-1, 1, n)
    tom = np.sin(2 * np.pi * (210 - 60 * t) * t)
    return (ruido * 0.8 + tom * 0.4) * np.exp(-t * 20)


def som_chimbal(n, rng, aberto=False):
    t = np.arange(n) / SR
    ruido = rng.uniform(-1, 1, n)
    ruido = np.diff(ruido, prepend=0)                   # realça agudos
    return ruido * np.exp(-t * (14 if aberto else 70))


def som_impacto(n, rng):
    """Batida grave metálica (usada na trilha industrial)."""
    t = np.arange(n) / SR
    ruido = rng.uniform(-1, 1, n)
    grave = np.sin(2 * np.pi * 55 * t) * 0.9
    metal = np.sin(2 * np.pi * 311 * t) * 0.3 + np.sin(2 * np.pi * 457 * t) * 0.2
    return (ruido * 0.35 + grave + metal) * np.exp(-t * 7)


# ----------------------------------------------------------------------------
# Sequenciador simples: tudo é medido em "passos" (semicolcheias, 16 por compasso)
# ----------------------------------------------------------------------------
class Faixa:
    def __init__(self, bpm, compassos, semente=1):
        self.bpm = bpm
        self.compassos = compassos
        self.passo = 60.0 / bpm / 4                         # duração de 1 passo (segundos)
        self.total = int(round(compassos * 16 * self.passo * SR))
        self.canais = {}
        self.rng = np.random.default_rng(semente)

    def _canal(self, nome):
        if nome not in self.canais:
            self.canais[nome] = np.zeros(self.total + SR)    # folga p/ cauda das notas
        return self.canais[nome]

    def _inserir(self, canal, passo_abs, amostras, vol):
        ini = int(round(passo_abs * self.passo * SR))
        if ini >= self.total:
            return
        fim = min(ini + len(amostras), len(canal))
        canal[ini:fim] += amostras[: fim - ini] * vol

    def nota(self, canal, compasso, passo, duracao, midi, vol=0.5, tipo="quad",
             duty=0.5, decaimento=0.0, vibrato=0.0):
        """Toca uma nota. compasso começa em 0; passo vai de 0 a 15; duracao em passos."""
        n = max(8, int(duracao * self.passo * SR))
        s = onda(tipo, freq(midi), n, duty, vibrato) * envelope(n, decaimento)
        self._inserir(self._canal(canal), compasso * 16 + passo, s, vol)

    def bumbo(self, compasso, passo, vol=0.9):
        self._inserir(self._canal("bateria"), compasso * 16 + passo, som_bumbo(int(0.28 * SR)), vol)

    def caixa(self, compasso, passo, vol=0.5):
        self._inserir(self._canal("bateria"), compasso * 16 + passo,
                      som_caixa(int(0.2 * SR), self.rng), vol)

    def chimbal(self, compasso, passo, vol=0.2, aberto=False):
        self._inserir(self._canal("bateria"), compasso * 16 + passo,
                      som_chimbal(int((0.25 if aberto else 0.06) * SR), self.rng, aberto), vol)

    def impacto(self, compasso, passo, vol=0.6):
        self._inserir(self._canal("bateria"), compasso * 16 + passo,
                      som_impacto(int(0.6 * SR), self.rng), vol)

    def eco(self, canal, passos, ganho=0.3):
        """Eco simples: soma uma cópia atrasada e mais baixa do canal."""
        c = self._canal(canal)
        atraso = int(passos * self.passo * SR)
        copia = np.zeros_like(c)
        copia[atraso:] = c[:-atraso] * ganho
        c += copia

    def salvar(self, nome, ganhos=None):
        mix = np.zeros(self.total)
        for canal, dados in self.canais.items():
            g = (ganhos or {}).get(canal, 1.0)
            mix += dados[: self.total] * g
        mix = np.tanh(mix * 1.2)                            # "limitador" suave
        mix = mix / np.max(np.abs(mix)) * 0.85
        PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
        caminho = PASTA_SAIDA / nome
        with wave.open(str(caminho), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((mix * 32767).astype("<i2").tobytes())
        seg = self.total / SR
        print(f"  ok  {nome}  {seg:5.1f}s  {self.bpm} BPM  {self.compassos} compassos")


def melodia(faixa, canal, compasso, notas, **kw):
    """notas = [(passo, duracao, 'A5'), ...] dentro de um compasso."""
    for passo, dur, nome in notas:
        faixa.nota(canal, compasso, passo, dur, m(nome), **kw)


# ----------------------------------------------------------------------------
# 1) PHISHER - leve e travessa (Dó maior, 150 BPM)
# ----------------------------------------------------------------------------
def musica_phisher():
    f = Faixa(150, 16, semente=11)
    prog = [("C", "M"), ("A", "m"), ("F", "M"), ("G", "M")] * 2          # 8 compassos
    frase = [
        [(0, 2, "E5"), (2, 2, "G5"), (4, 2, "E5"), (6, 2, "C5"), (8, 2, "D5"), (10, 2, "E5"), (12, 4, "G5")],
        [(0, 2, "A5"), (2, 2, "C6"), (4, 2, "A5"), (6, 2, "E5"), (8, 2, "E5"), (10, 2, "A5"), (12, 4, "C6")],
        [(0, 2, "A5"), (2, 2, "F5"), (4, 2, "A5"), (6, 2, "C6"), (8, 2, "A5"), (10, 2, "G5"), (12, 4, "F5")],
        [(0, 2, "G5"), (2, 2, "B5"), (4, 2, "D6"), (6, 2, "B5"), (8, 2, "G5"), (10, 2, "A5"), (12, 2, "B5"), (14, 2, "D6")],
        [(0, 2, "C6"), (2, 2, "B5"), (4, 2, "G5"), (6, 2, "E5"), (8, 4, "G5"), (12, 4, "C6")],
        [(0, 2, "A5"), (2, 2, "G5"), (4, 2, "E5"), (6, 2, "C5"), (8, 4, "E5"), (12, 4, "A5")],
        [(0, 2, "D6"), (2, 2, "C6"), (4, 2, "A5"), (6, 2, "F5"), (8, 2, "A5"), (10, 2, "D6"), (12, 4, "F6")],
        [(0, 2, "E6"), (2, 2, "D6"), (4, 2, "B5"), (6, 2, "G5"), (8, 2, "B5"), (10, 2, "D6"), (12, 4, "G6")],
    ]
    for c in range(16):
        raiz, qual = prog[c % 8]
        tons = acorde(raiz + "3", qual)
        # baixo "oom-pah" saltitante
        for passo, grau in ((0, 0), (4, 2), (8, 0), (12, 2)):
            f.nota("baixo", c, passo, 3, tons[grau] - 12, vol=0.5, duty=0.25, decaimento=10)
        # acordes no contratempo
        for passo in (2, 6, 10, 14):
            for t in tons:
                f.nota("acorde", c, passo, 1.5, t + 12, vol=0.08, tipo="tri", decaimento=6)
        # melodia (segunda metade ganha oitava dobrada)
        melodia(f, "lead", c, frase[c % 8], vol=0.28, duty=0.25, decaimento=3)
        if c >= 8:
            melodia(f, "lead2", c, [(p, d, "%s%d" % (n[:-1], int(n[-1]) + 1)) for p, d, n in frase[c % 8]],
                    vol=0.10, duty=0.125, decaimento=5)
            for i, passo in enumerate(range(0, 16, 2)):          # arpejo saltitante
                f.nota("arpejo", c, passo + 1, 1, tons[i % 3] + 24, vol=0.07, tipo="tri", decaimento=8)
        # bateria leve
        f.bumbo(c, 0, 0.6)
        f.bumbo(c, 8, 0.5)
        f.caixa(c, 4, 0.22)
        f.caixa(c, 12, 0.22)
        for passo in range(0, 16, 2):
            f.chimbal(c, passo, 0.08 if c < 8 else 0.12)
    f.eco("lead", 3, 0.28)
    f.salvar("phisher.wav", {"bateria": 0.9, "baixo": 0.9})


# ----------------------------------------------------------------------------
# 2) RANSOM - tensa e industrial (Ré menor frígio, 118 BPM)
# ----------------------------------------------------------------------------
def musica_ransom():
    f = Faixa(118, 16, semente=22)
    prog = [("D", "m"), ("D", "m"), ("Bb", "M"), ("A", "M"),
            ("D", "m"), ("D", "m"), ("Eb", "M"), ("A", "M"),
            ("G", "m"), ("D", "m"), ("Bb", "M"), ("A", "M"),
            ("G", "m"), ("D", "m"), ("Eb", "M"), ("A", "M")]
    alarme = [(0, 2, "A5"), (3, 1, "A5"), (4, 2, "Eb6"), (8, 2, "A5"), (10, 2, "Bb5"), (12, 4, "A5")]
    resposta = [(0, 2, "D6"), (2, 2, "C6"), (4, 2, "A5"), (6, 2, "F5"), (8, 4, "E5"), (12, 4, "D5")]
    for c in range(16):
        raiz, qual = prog[c]
        tons = acorde(raiz + "3", qual)
        raiz_baixo = tons[0] - 12
        # baixo pulsante em semicolcheias (som "serrilhado")
        for passo in range(16):
            forte = passo in (0, 3, 6, 10, 12)
            alto = passo in (7, 15)
            f.nota("baixo", c, passo, 1.1, raiz_baixo + (12 if alto else 0),
                   vol=0.42 if forte else 0.26, duty=0.125, decaimento=14)
        # pad sombrio sustentado
        for t in tons:
            f.nota("pad", c, 0, 16, t, vol=0.05, tipo="serra", vibrato=1.0)
        # melodia de alarme (compassos pares: alarme; ímpares: resposta)
        if c % 4 == 0:
            melodia(f, "lead", c, alarme, vol=0.24, duty=0.5, decaimento=2)
        elif c % 4 == 1:
            melodia(f, "lead", c, resposta, vol=0.24, duty=0.5, decaimento=2)
        else:
            # arpejos "digitais" rápidos sobre o acorde
            ordem = [2, 1, 0, 1, 2, 1, 0, 1]
            for i, passo in enumerate(range(0, 16, 2)):
                f.nota("lead", c, passo, 1.6, tons[ordem[i] % 3] + 24, vol=0.15, duty=0.25, decaimento=6)
        # bateria industrial
        for passo in (0, 4, 8, 12):
            f.bumbo(c, passo, 0.85)
        f.caixa(c, 4, 0.45)
        f.caixa(c, 12, 0.45)
        for passo in (2, 6, 10, 14):
            f.chimbal(c, passo, 0.18, aberto=True)
        for passo in (1, 3, 5, 7, 9, 11, 13, 15):
            f.chimbal(c, passo, 0.06)
        if c % 2 == 0:
            f.impacto(c, 0, 0.35)
    f.eco("lead", 6, 0.3)
    f.salvar("ransom.wav", {"bateria": 0.9, "baixo": 1.0})


# ----------------------------------------------------------------------------
# 3a) TRÓIA fase 1 - épica, baixo em galope (Lá menor, 138 BPM)
# ----------------------------------------------------------------------------
PROG_TROIA = [("A", "m"), ("F", "M"), ("C", "M"), ("G", "M"),
              ("A", "m"), ("F", "M"), ("E", "M"), ("E", "M")]
HEROI = [
    [(0, 4, "A5"), (4, 2, "C6"), (6, 2, "B5"), (8, 4, "A5"), (12, 4, "E5")],
    [(0, 4, "F5"), (4, 2, "A5"), (6, 2, "G5"), (8, 4, "F5"), (12, 4, "C5")],
    [(0, 4, "E5"), (4, 2, "G5"), (6, 2, "C6"), (8, 4, "B5"), (12, 4, "G5")],
    [(0, 4, "D5"), (4, 2, "G5"), (6, 2, "A5"), (8, 4, "B5"), (12, 4, "D6")],
    [(0, 4, "A5"), (4, 2, "C6"), (6, 2, "B5"), (8, 4, "A5"), (12, 4, "E6")],
    [(0, 4, "F6"), (4, 2, "E6"), (6, 2, "D6"), (8, 4, "C6"), (12, 4, "A5")],
    [(0, 2, "E5"), (2, 2, "G#5"), (4, 2, "B5"), (6, 2, "G#5"), (8, 8, "E6")],
    [(0, 2, "D6"), (2, 2, "B5"), (4, 2, "G#5"), (6, 2, "E5"), (8, 8, "B5")],
]


def musica_troia_cavalo():
    f = Faixa(138, 16, semente=33)
    for c in range(16):
        raiz, qual = PROG_TROIA[c % 8]
        tons = acorde(raiz + "3", qual)
        # baixo em galope: "dum, da-da" a cada tempo
        for tempo in range(4):
            base = tempo * 4
            f.nota("baixo", c, base, 2, tons[0] - 12, vol=0.5, duty=0.5, decaimento=5)
            f.nota("baixo", c, base + 2, 1, tons[0] - 12, vol=0.4, duty=0.5, decaimento=8)
            f.nota("baixo", c, base + 3, 1, tons[0] - 12 + (7 if tempo % 2 else 0), vol=0.4, duty=0.5, decaimento=8)
        # cordas (pad de triângulo + serra) para dar corpo
        for t in tons:
            f.nota("pad", c, 0, 16, t, vol=0.045, tipo="serra", vibrato=1.2)
        # melodia heróica
        melodia(f, "lead", c, HEROI[c % 8], vol=0.3, duty=0.25, decaimento=1.5, vibrato=1.0)
        if c >= 8:
            # segunda metade: harmonia em terças e arpejo rápido
            melodia(f, "lead2", c, [(p, d, "%s%d" % (n[:-1], int(n[-1]) - 1)) for p, d, n in HEROI[c % 8]],
                    vol=0.11, duty=0.125, decaimento=2)
            for i, passo in enumerate(range(0, 16)):
                f.nota("arpejo", c, passo, 1, tons[i % 3] + 24, vol=0.05, tipo="tri", decaimento=10)
        # bateria de marcha
        f.bumbo(c, 0, 0.9)
        f.bumbo(c, 8, 0.8)
        if c % 2 == 1:
            f.bumbo(c, 6, 0.6)
        f.caixa(c, 4, 0.5)
        f.caixa(c, 12, 0.5)
        f.caixa(c, 14, 0.25)
        for passo in range(0, 16, 2):
            f.chimbal(c, passo, 0.12)
    f.eco("lead", 4, 0.3)
    f.salvar("troia_cavalo.wav", {"bateria": 0.9, "baixo": 1.0})


# ----------------------------------------------------------------------------
# 3b) TRÓIA fase 2 (dragão) - acelerada e agressiva (Lá menor harmônico, 172 BPM)
# ----------------------------------------------------------------------------
def musica_troia_dragao():
    f = Faixa(172, 16, semente=44)
    prog = [("A", "m"), ("F", "M"), ("D", "m"), ("E", "M")] * 4
    frase = [
        [(0, 2, "E6"), (2, 2, "A5"), (4, 2, "C6"), (6, 2, "E6"), (8, 4, "A6"), (12, 4, "E6")],
        [(0, 2, "F6"), (2, 2, "A5"), (4, 2, "C6"), (6, 2, "F6"), (8, 4, "A6"), (12, 4, "F6")],
        [(0, 2, "D6"), (2, 2, "F5"), (4, 2, "A5"), (6, 2, "D6"), (8, 4, "F6"), (12, 4, "D6")],
        [(0, 2, "E6"), (2, 2, "G#5"), (4, 2, "B5"), (6, 2, "E6"), (8, 2, "G#6"), (10, 2, "B6"), (12, 4, "E6")],
    ]
    for c in range(16):
        raiz, qual = prog[c]
        tons = acorde(raiz + "3", qual)
        # baixo pulsante alternando oitavas
        for passo in range(16):
            oitava = 12 if passo % 2 else 0
            f.nota("baixo", c, passo, 1.2, tons[0] - 12 + oitava, vol=0.42 if passo % 4 == 0 else 0.3,
                   duty=0.25, decaimento=14)
        # power chord sustentado
        for t in (tons[0], tons[2], tons[0] + 12):
            f.nota("pad", c, 0, 16, t, vol=0.05, tipo="serra", vibrato=2.0)
        # melodia aguda
        melodia(f, "lead", c, frase[c % 4], vol=0.27, duty=0.25, decaimento=1.5, vibrato=1.5)
        # arpejos rápidos em 16 avos (subindo e descendo)
        ordem = [0, 1, 2, 1] * 4
        for passo in range(16):
            f.nota("arpejo", c, passo, 1, tons[ordem[passo] % 3] + 24, vol=0.07, duty=0.125, decaimento=9)
        # bateria dupla (double time)
        for passo in (0, 3, 6, 8, 11):
            f.bumbo(c, passo, 0.85)
        f.caixa(c, 4, 0.5)
        f.caixa(c, 12, 0.5)
        if c % 4 == 3:                                   # rufar de caixa no fim da frase
            for passo in (13, 14, 15):
                f.caixa(c, passo, 0.35)
        for passo in range(16):
            f.chimbal(c, passo, 0.1 if passo % 2 else 0.14)
    f.eco("lead", 3, 0.3)
    f.salvar("troia_dragao.wav", {"bateria": 0.9, "baixo": 1.0})


if __name__ == "__main__":
    print("Sintetizando músicas dos chefões...")
    musica_phisher()
    musica_ransom()
    musica_troia_cavalo()
    musica_troia_dragao()
    print("Pronto!")
