
import pygame


class Configuracoes:
    def __init__(self):
        self.volume = 0.8
        self.modo_teste = False

        # Armazena cada som e seu volume original
        self.sons = []

        # Volume original da música atual
        self.volume_base_musica = 1.0

    def definir_volume(self, volume):
        self.volume = max(0.0, min(1.0, float(volume)))

        if pygame.mixer.get_init():

            # Atualiza o volume da música atual
            pygame.mixer.music.set_volume(
                self.volume_base_musica * self.volume
            )

            # Atualiza os efeitos sonoros
            for som, volume_base in self.sons:
                som.set_volume(volume_base * self.volume)

    def carregar_som(self, caminho, volume_base=1.0):
        som = pygame.mixer.Sound(caminho)

        volume_base = max(0.0, min(1.0, float(volume_base)))

        som.set_volume(volume_base * self.volume)

        # Registra o som e seu volume original
        self.sons.append((som, volume_base))

        return som

    def definir_volume_musica(self, volume_base):
        self.volume_base_musica = max(
            0.0, min(1.0, float(volume_base))
        )

        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(
                self.volume_base_musica * self.volume
            )

    def tempo_espera(self, tempo_normal, tempo_teste):
        return tempo_teste if self.modo_teste else tempo_normal


config = Configuracoes()
