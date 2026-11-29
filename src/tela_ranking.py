import pygame as pg

if __package__:
    from .ranking import melhores
    from .settings import WIDTH, HEIGHT
else:
    from ranking import melhores
    from settings import WIDTH, HEIGHT


class Tela_Ranking:
    """Exibe o ranking Top 10 com colunas alinhadas em um painel centralizado.

    Parâmetros (no construtor):
        game (Game): Instância principal do jogo.
    """

    def __init__(self, game):
        """Configura fontes usadas na tela de ranking.

        Parâmetros:
            game (Game): Instância principal do jogo.
        """
        self.game = game
        self.fonte_titulo = pg.font.SysFont("arial", 58, bold=True)
        self.fonte_cabecalho = pg.font.SysFont("arial", 24, bold=True)
        self.fonte_item = pg.font.SysFont("arial", 28, bold=True)
        self.fonte_instrucao = pg.font.SysFont("arial", 22)

    def draw(self):
        """Desenha o painel de ranking com colunas alinhadas e destaque para o pódio.

        Parâmetros:
            Nenhum.
        """
        screen = self.game.screen
        screen.fill((12, 16, 24))

        titulo = self.fonte_titulo.render("RANKING TOP 10", True, (255, 215, 70))
        screen.blit(titulo, titulo.get_rect(center=(WIDTH // 2, 76)))

        painel = pg.Rect(0, 0, 780, 640)
        painel.center = (WIDTH // 2, HEIGHT // 2 + 20)
        pg.draw.rect(screen, (20, 26, 36), painel, border_radius=14)
        pg.draw.rect(screen, (75, 95, 125), painel, 2, border_radius=14)

        col_pos = painel.left + 44
        col_nome = painel.left + 150
        col_pontos_dir = painel.right - 44

        y_cabecalho = painel.top + 28
        screen.blit(self.fonte_cabecalho.render("POS.", True, (0, 200, 255)), (col_pos, y_cabecalho))
        screen.blit(self.fonte_cabecalho.render("JOGADOR", True, (0, 200, 255)), (col_nome, y_cabecalho))
        lbl_pts = self.fonte_cabecalho.render("PONTOS", True, (0, 200, 255))
        screen.blit(lbl_pts, (col_pontos_dir - lbl_pts.get_width(), y_cabecalho))
        pg.draw.line(
            screen,
            (55, 70, 95),
            (painel.left + 28, y_cabecalho + 40),
            (painel.right - 28, y_cabecalho + 40),
            1,
        )

        jogadores = melhores(10)

        if not jogadores:
            texto = self.fonte_item.render(
                "Nenhuma pontuação registrada ainda!",
                True,
                (190, 200, 215),
            )
            screen.blit(texto, texto.get_rect(center=painel.center))
        else:
            for i, (nome, pontos) in enumerate(jogadores):
                y = painel.top + 86 + i * 52
                linha_rect = pg.Rect(painel.left + 24, y - 6, painel.width - 48, 44)
                if i % 2 == 0:
                    pg.draw.rect(screen, (26, 34, 48), linha_rect, border_radius=8)

                if i == 0:
                    cor = (255, 215, 70)
                elif i == 1:
                    cor = (205, 212, 222)
                elif i == 2:
                    cor = (218, 145, 75)
                else:
                    cor = (235, 240, 248)

                surf_pos = self.fonte_item.render(f"#{i + 1:02d}", True, cor)
                surf_nome = self.fonte_item.render(str(nome), True, cor)
                surf_pts = self.fonte_item.render(str(pontos), True, cor)

                screen.blit(surf_pos, (col_pos, y))
                screen.blit(surf_nome, (col_nome, y))
                screen.blit(surf_pts, (col_pontos_dir - surf_pts.get_width(), y))

        instrucao = self.fonte_instrucao.render(
            "Pressione ESC para voltar ao menu",
            True,
            (145, 160, 180),
        )
        screen.blit(instrucao, instrucao.get_rect(center=(WIDTH // 2, HEIGHT - 36)))

    def tratar_evento(self, event):
        """Volta ao menu principal ao pressionar ESC.

        Parâmetros:
            event (pygame.event.Event): Evento capturado no loop principal.
        """
        if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
            self.game.estado = "menu"
