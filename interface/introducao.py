import pygame

from classes.inimigos import CHEFES
from constantes import (CURA_VALOR, DANO_CONTATO, DROP_CURA_INTERVALO,
                        DROP_TURBO_INTERVALO, TURBO_DURACAO,
                        TURBO_MULTIPLICADOR, VIDA_BYTE)

CIANO = (97, 226, 255)
BRANCO = (239, 248, 255)


class TelaIntroducao:
    def __init__(self, largura, imagens):
        self.meio = largura // 2
        self.imagens = imagens
        self.titulo = pygame.font.Font(None, 72)
        self.fonte = pygame.font.Font(None, 36)
        self.botao = pygame.Rect(0, 0, 440, 70)
        self.botao.center = (self.meio, 920)

    def processar_eventos(self, eventos):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return "menu"
                if evento.key == pygame.K_RETURN:
                    return "jogando"
            if (evento.type == pygame.MOUSEBUTTONUP and evento.button == 1
                    and self.botao.collidepoint(evento.pos)):
                return "jogando"
        return "introducao"

    def escrever(self, tela, texto, x, y, cor=BRANCO, fonte=None):
        imagem = (fonte or self.fonte).render(texto, True, cor)
        tela.blit(imagem, imagem.get_rect(center=(x, y)))

    def desenhar(self, tela, mouse):
        tela.fill((9, 15, 32))
        self.escrever(tela, "A MISSÃO DE BYTE", self.meio, 95, CIANO, self.titulo)

        historia = (
            "No futuro, os protocolos de criptografia foram quebrados.",
            "Malwares, ransomwares e trojans aterrorizam a população.",
            "Byte é a última esperança da humanidade. Para salvá-la, ele precisa",
            "derrotar seu arquirrival Tróia e recuperar os Pergaminhos Criptográficos.",
        )
        for linha, texto in enumerate(historia):
            self.escrever(tela, texto, self.meio, 180 + linha * 42)

        vida = f"Byte começa com {VIDA_BYTE} HP e perde {DANO_CONTATO} HP por contato."
        self.escrever(tela, vida, self.meio, 385)

        aumento = round((TURBO_MULTIPLICADOR - 1) * 100)
        itens = (
            ("Cura", "CURA", (f"Cai a cada {DROP_CURA_INTERVALO} abates.",
                              f"Recupera {CURA_VALOR} HP.")),
            ("Turbo", "TURBO", (f"Cai a cada {DROP_TURBO_INTERVALO} abates.",
                                f"+{aumento}% no movimento, na velocidade",
                                "dos projéteis e na cadência de tiro.",
                                f"Dura {TURBO_DURACAO} segundos.")),
            ("Pergaminhos", "PERGAMINHO CRIPTOGRÁFICO",
             ("Cada chefe derrotado deixa um.", "Encoste nele para coletar.")),
        )
        for coluna, (chave, nome, descricao) in enumerate(itens):
            x = self.meio + (coluna - 1) * 516
            caixa = pygame.Rect(x - 246, 438, 492, 255)
            pygame.draw.rect(tela, (15, 28, 52), caixa, border_radius=12)
            pygame.draw.rect(tela, CIANO, caixa, 2, border_radius=12)
            imagem = self.imagens[chave]
            tela.blit(imagem, imagem.get_rect(center=(x, 486)))
            self.escrever(tela, nome, x, 542, CIANO)
            for linha, texto in enumerate(descricao):
                self.escrever(tela, texto, x, 576 + linha * 29)

        objetivo = f"Recolha os {len(CHEFES)} Pergaminhos Criptográficos para zerar o jogo."
        self.escrever(tela, objetivo, self.meio, 755, CIANO)
        self.escrever(tela, "WASD para mover  •  Mouse para mirar  •  Clique ou Espaço para atirar",
                      self.meio, 816)
        cor = (28, 78, 108) if self.botao.collidepoint(mouse) else (19, 42, 68)
        pygame.draw.rect(tela, cor, self.botao, border_radius=10)
        pygame.draw.rect(tela, CIANO, self.botao, 2, border_radius=10)
        self.escrever(tela, "Começar missão", *self.botao.center)
        self.escrever(tela, "Enter para começar  •  Esc para voltar", self.meio, 994)
