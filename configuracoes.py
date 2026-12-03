import pygame


class Configuracoes:
    def __init__(self):
        self.volume = 0.8
        self.modo_teste = False
        self.sons = []

    def definir_volume(self, volume):
        self.volume = max(0.0, min(1.0, float(volume)))
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self.volume)
            for som in self.sons:
                som.set_volume(self.volume)

    def carregar_som(self, caminho):
        som = pygame.mixer.Sound(caminho)
        som.set_volume(self.volume)
        self.sons.append(som)
        return som

    def tempo_espera(self, tempo_normal, tempo_teste):
        return tempo_teste if self.modo_teste else tempo_normal


config = Configuracoes()
