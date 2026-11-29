import pygame as pg
try:
    from .ranking import limpar_nome, LIMITE_NOME
except ImportError:
    from ranking import limpar_nome, LIMITE_NOME

class Tela_inicial:
    """Gerencia a exibição e navegação pelo teclado na tela inicial do jogo.

    Parâmetros (no construtor):
        game (Game): Instância principal do jogo, usada para acessar `screen`,
            `iniciar_jogo()` e `sair()`.
    """

    def __init__(self, game):
        """Configura fontes e opções do menu principal.

        Parâmetros:
            game (Game): Instância principal do jogo.
        """
        self.game = game
        self.fonte_titulo = pg.font.SysFont('arial', 72, bold=True)
        self.fonte_subtitulo = pg.font.SysFont('arial', 26)
        self.fonte_opcao = pg.font.SysFont('arial', 34, bold=True)
        self.fonte_dica = pg.font.SysFont('arial', 21)
        self.opcoes = ["Nome", "Jogar", "Guia", "Consultar rankings", "Sair do jogo"]
        self.selecionada = 0
        self.nome = ""
        self.digitando = False
        self.aviso = ""

    def tratar_evento(self, evento):
        """Navega pelas opções com W/S ou setas e confirma com Enter ou Espaço.

        Parâmetros:
            evento (pygame.event.Event): Evento capturado no loop de eventos do Pygame.
        """
        if self.digitando:
            if evento.type == pg.KEYDOWN:
                self.tratar_digitacao(evento)
            return
        if evento.type == pg.KEYDOWN:
            if evento.key in (pg.K_UP, pg.K_w):
                self.selecionada = (self.selecionada - 1) % len(self.opcoes)
            elif evento.key in (pg.K_DOWN, pg.K_s):
                self.selecionada = (self.selecionada + 1) % len(self.opcoes)
            elif evento.key in (pg.K_RETURN, pg.K_SPACE):
                self.confirmar()

    def tratar_digitacao(self, evento):
        """Aplica uma tecla ao nome em edição.

        Parâmetros:
            evento (pygame.event.Event): Evento KEYDOWN do Pygame.
        """
        if evento.key in (pg.K_RETURN, pg.K_KP_ENTER):
            self.nome = limpar_nome(self.nome)
            self.digitando = False

            if self.nome:
                self.selecionada = self.opcoes.index("Jogar")
        elif evento.key == pg.K_BACKSPACE:
            self.nome = self.nome[:-1]
        elif evento.unicode and evento.unicode.isprintable() and evento.unicode != ";":

            if len(self.nome) < LIMITE_NOME:
                self.nome += evento.unicode

        self.aviso = ""    
        
    def confirmar(self):
        """Executa a ação correspondente à opção atualmente selecionada.

        Parâmetros:
            Nenhum (usa `self.opcoes[self.selecionada]`).
        """
        opcao_atual = self.opcoes[self.selecionada]
        if opcao_atual == "Nome":
            self.digitando = True
            self.aviso = ""
        elif opcao_atual == "Jogar":
            if not limpar_nome(self.nome):
                self.selecionada = self.opcoes.index("Nome")
                self.digitando = True
                self.aviso = "Digite um nome para jogar"
                return
            self.game.nome_jogador = limpar_nome(self.nome)
            self.game.iniciar_introducao()
        elif opcao_atual == "Sair do jogo":
            self.game.sair()
        elif opcao_atual == "Guia":                  # NOVO
            self.game.estado = "guia"                # NOVO
        elif opcao_atual == "Consultar rankings":    # NOVO PACAS 28/11
            self.game.estado = "ranking"    

    def texto_opcao(self, indice):
        """Monta o texto exibido para uma opção (o campo de nome mostra o valor digitado).

        Parâmetros:
            indice (int): Posição da opção em `self.opcoes`.
        """
        opcao = self.opcoes[indice]
        if opcao != "Nome":
            return opcao
        if self.nome or self.digitando:
            return f"Nome: {self.nome}"
        return "Nome: (Enter para digitar)"

    def draw(self):
        """Desenha o título do jogo, botões estilizados e o aviso na tela.

        Parâmetros:
            Nenhum (desenha diretamente em `self.game.screen`).
        """
        tela = self.game.screen
        largura, altura = tela.get_size()
        tela.fill((12, 16, 24))

        titulo = self.fonte_titulo.render("Try // Except", True, (240, 245, 255))
        rect_titulo = titulo.get_rect(center=(largura // 2, 150))
        tela.blit(titulo, rect_titulo)

        subtitulo = self.fonte_subtitulo.render("Sobreviva ao expediente programando na mão", True, (0, 200, 255))
        tela.blit(subtitulo, subtitulo.get_rect(center=(largura // 2, 212)))
        pg.draw.line(tela, (45, 65, 95), (largura // 2 - 260, 248), (largura // 2 + 260, 248), 2)

        inicio_y = 305
        espacamento = 72
        largura_botao, altura_botao = 520, 56

        for indice in range(len(self.opcoes)):
            selecionado = indice == self.selecionada
            rect_botao = pg.Rect(0, 0, largura_botao, altura_botao)
            rect_botao.center = (largura // 2, inicio_y + indice * espacamento)

            if selecionado:
                cor_fundo = (24, 42, 66)
                cor_borda = (255, 215, 70) if not self.digitando else (0, 210, 255)
                cor_texto = (255, 225, 90)
            else:
                cor_fundo = (20, 26, 36)
                cor_borda = (55, 68, 90)
                cor_texto = (185, 195, 210)

            pg.draw.rect(tela, cor_fundo, rect_botao, border_radius=10)
            pg.draw.rect(tela, cor_borda, rect_botao, 2, border_radius=10)

            texto = self.texto_opcao(indice)
            if self.digitando and self.opcoes[indice] == "Nome":
                texto += "|"
            superficie = self.fonte_opcao.render(texto, True, cor_texto)
            tela.blit(superficie, superficie.get_rect(center=rect_botao.center))

        # Aviso (ex.: "Digite um nome para jogar") abaixo do último botão
        if self.aviso:
            y_aviso = inicio_y + len(self.opcoes) * espacamento + 16
            aviso_surf = self.fonte_subtitulo.render(self.aviso, True, (255, 95, 95))
            tela.blit(aviso_surf, aviso_surf.get_rect(center=(largura // 2, y_aviso)))

        rodape = self.fonte_dica.render(
            "W/S ou Setas: navegar   •   Enter / Espaço: confirmar   •   ESC: sair",
            True,
            (130, 145, 165),
        )
        tela.blit(rodape, rodape.get_rect(center=(largura // 2, altura - 36)))
