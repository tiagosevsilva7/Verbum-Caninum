from pathlib import Path


import pygame


COR_BOTAO = (52, 152, 219)
COR_HOVER = (41, 128, 185)
COR_SAIR = (231, 76, 60)
COR_SAIR_HOVER = (192, 57, 43)
BRANCO = (255, 255, 255)




class TelaMenu:
    def __init__(self, largura=1280, altura=720):
        self.largura = largura
        self.altura = altura


        self.fonte_titulo = pygame.font.SysFont(
            "arial", 64, bold=True
        )


        self.fonte_botao = pygame.font.SysFont(
            "arial", 28, bold=True
        )


        # Carrega a imagem de fundo
        self.fundo = self._carregar_imagem(
            "assets/menu/fundo_menu.png",
            (largura, altura),
            alpha=False
        )


        # Dimensões proporcionais dos botões
        largura_btn = int(largura * 0.30)
        altura_btn = int(altura * 0.15)


        # Espaçamento entre os botões
        espacamento = int(altura * 0.02)


        # Posicionamento horizontal
        centro_x = int(largura * 0.55) - largura_btn // 2


        # Posicionamento vertical inicial
        inicio_y = int(altura * 0.37)


        # Configurações dos botões
        configuracoes = [
            ("JOGAR", "jogando", "jogar", COR_BOTAO, COR_HOVER),
            ("OPÇÕES", "opcoes", "opcoes", COR_BOTAO, COR_HOVER),
            ("SAIR", "sair", "sair", COR_SAIR, COR_SAIR_HOVER),
        ]


        self.botoes = []


        for i, config in enumerate(configuracoes):
            texto, destino, arquivo, cor, cor_hover = config


            pos_y = inicio_y + i * (altura_btn + espacamento)


            self.botoes.append({
                "texto": texto,
                "destino": destino,


                "rect": pygame.Rect(
                    centro_x,
                    pos_y,
                    largura_btn,
                    altura_btn
                ),


                "cor": cor,
                "cor_hover": cor_hover,


                "img": self._carregar_imagem(
                    f"assets/menu/btn_{arquivo}.png",
                    (largura_btn, altura_btn)
                ),


                "img_hover": self._carregar_imagem(
                    f"assets/menu/btn_{arquivo}_hover.png",
                    (largura_btn, altura_btn)
                ),
            })


    def _carregar_imagem(self, caminho, tamanho, alpha=True):
        caminho = Path(__file__).resolve().parent.parent / caminho
        if not caminho.is_file():
            return None


        imagem = pygame.image.load(caminho)


        # Imagem de fundo: ocupa toda a tela
        if not alpha:
            imagem = imagem.convert()
            return pygame.transform.scale(imagem, tamanho)


        imagem = imagem.convert_alpha()


        # Remove margens transparentes
        limites = imagem.get_bounding_rect(min_alpha=10)


        if limites.width > 0 and limites.height > 0:
            imagem = imagem.subsurface(limites).copy()


        # Obtém as dimensões originais
        largura_original, altura_original = imagem.get_size()


        # Calcula a escala sem deformar a imagem
        escala = min(
            tamanho[0] / largura_original,
            tamanho[1] / altura_original
        )


        nova_largura = max(1, int(largura_original * escala))
        nova_altura = max(1, int(altura_original * escala))


        # Redimensiona preservando a pixel art
        imagem = pygame.transform.scale(
            imagem,
            (nova_largura, nova_altura)
        )


        # Centraliza a imagem na superfície do botão
        superficie = pygame.Surface(tamanho, pygame.SRCALPHA)


        rect_imagem = imagem.get_rect(
            center=(tamanho[0] // 2, tamanho[1] // 2)
        )


        superficie.blit(imagem, rect_imagem)


        return superficie


    def processar_eventos(self, eventos, pos_mouse):


        for evento in eventos:


            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:


                for botao in self.botoes:


                    if botao["rect"].collidepoint(evento.pos):
                        return botao["destino"]


        return "menu"


    def desenhar(self, tela, pos_mouse):


        # Desenha o fundo
        if self.fundo is not None:
            tela.blit(self.fundo, (0, 0))


        else:
            tela.fill((8, 12, 30))


            titulo = self.fonte_titulo.render(
                "VERBUM CANINUM", True, BRANCO
            )


            tela.blit(
                titulo,
                titulo.get_rect(center=(self.largura // 2, 165))
            )


        # Desenha os botões
        for botao in self.botoes:


            rect = botao["rect"]
            em_cima = rect.collidepoint(pos_mouse)


            if botao["img"] is not None:


                arte = botao["img"]


                if em_cima and botao["img_hover"] is not None:
                    arte = botao["img_hover"]


                pos_desenho = rect.topleft


                # Efeito hover quando não existe imagem específica
                if em_cima and botao["img_hover"] is None:
                    pos_desenho = (rect.x, rect.y - 3)


                tela.blit(arte, pos_desenho)


            else:


                cor = botao["cor_hover"] if em_cima else botao["cor"]


                pygame.draw.rect(
                    tela, cor, rect, border_radius=10
                )


                txt_surf = self.fonte_botao.render(
                    botao["texto"], True, BRANCO
                )


                tela.blit(
                    txt_surf,
                    txt_surf.get_rect(center=rect.center)
                )
