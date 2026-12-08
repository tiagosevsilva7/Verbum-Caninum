from configuracoes import config

sons = {}

def carregar_sons():

    # Evita carregar os sons mais de uma vez
    if sons:
        return

    sons["entrada"] = config.carregar_som(
        "assets/sons/barulho_botao_entrada.mp3",
        0.3
    )

    sons["saida"] = config.carregar_som(
        "assets/sons/som_botao_saida1.mp3",
        0.5
    )

    sons["Turbo"] = config.carregar_som(
        "assets/sons/som_turbo.ogg",
        0.1
    )

    sons["Cura"] = config.carregar_som(
        "assets/sons/som_vida1.mp3",
        0.2
    )

    sons["Pergaminhos"] = config.carregar_som(
        "assets/sons/som_pergaminho.mp3",
        0.5
    )

    sons["tiro"] = config.carregar_som(
        "assets/sons/som_bala.mp3",
        0.05
    )

    sons["dano"] = config.carregar_som(
        "assets/sons/perdeu_vida_som.ogg",
        0.5
    )

def botao_barulho_entrada():
    sons["entrada"].play()

def barulho_botao_saida():
    sons["saida"].play()

def som_dos_coletaveis(nome):
    if nome in ("Turbo", "Cura", "Pergaminhos"):
        sons[nome].play()

def som_tiro():
    sons["tiro"].play()

def levou_dano():
    sons["dano"].play()