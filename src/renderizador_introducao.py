"""Cenas ilustradas e controles da abertura; nenhuma regra da partida aqui."""
import pygame as pg

if __package__:
    from .settings import PASTA_ABERTURA
else:
    from settings import PASTA_ABERTURA


class RenderizadorIntroducao:
    DURACAO_MOVIMENTO_FUNDO = 7.0  # Apenas animação; não limita a leitura.
    COR_TEXTO = (238, 242, 242)
    COR_SUAVE = (174, 193, 199)
    COR_DESTAQUE = (244, 190, 104)

    def __init__(self, screen):
        self.screen = screen
        self.largura, self.altura = screen.get_size()
        self.escala = min(self.largura / 1600, self.altura / 900)
        self.deslocamento = ((self.largura - 1600 * self.escala) / 2,
                             (self.altura - 900 * self.escala) / 2)
        self.fontes = {
            "marca": pg.font.SysFont("arial", self._px(24), bold=True),
            "titulo": pg.font.SysFont("arial", self._px(42), bold=True),
            "corpo": pg.font.SysFont("arial", self._px(27)),
            "email_titulo": pg.font.SysFont("arial", self._px(32), bold=True),
            "email": pg.font.SysFont("arial", self._px(26)),
            "pequena": pg.font.SysFont("arial", self._px(22)),
            "botao": pg.font.SysFont("arial", self._px(22), bold=True),
        }
        self.botao_avancar = self._rect(1080, 818, 235, 48)
        self.botao_pular = self._rect(1331, 818, 221, 48)
        self.areas_texto = []
        self.fundos = {nome: self._carregar_fundo(nome)
                       for nome in ("acordar.jpg", "escritorio.jpg")}
        self.sombra = pg.Surface(screen.get_size(), pg.SRCALPHA)
        for y in range(self.altura):
            alpha = round(30 + 145 * (y / max(1, self.altura - 1)) ** 2)
            pg.draw.line(self.sombra, (4, 11, 19, alpha), (0, y), (self.largura, y))
        self.fade = pg.Surface(screen.get_size())
        self.fade.fill((5, 10, 18))

    def _px(self, tamanho):
        return max(1, round(tamanho * self.escala))

    def _rect(self, x, y, largura, altura):
        ox, oy = self.deslocamento
        return pg.Rect(round(ox + x * self.escala), round(oy + y * self.escala),
                       self._px(largura), self._px(altura))

    def _carregar_fundo(self, nome):
        """Lê e prepara o fundo uma vez, com folga para movimento discreto."""
        try:
            imagem = pg.image.load(str(PASTA_ABERTURA / nome)).convert()
        except (pg.error, OSError):
            imagem = pg.Surface((16, 9))
            imagem.fill((18, 33, 46))
        fator = max((self.largura + self._px(32)) / imagem.get_width(),
                    (self.altura + self._px(18)) / imagem.get_height())
        return pg.transform.scale(imagem, (round(imagem.get_width() * fator),
                                          round(imagem.get_height() * fator)))

    def _texto(self, texto, x, y, fonte="corpo", cor=None):
        superficie = self.fontes[fonte].render(texto, True, cor or self.COR_TEXTO)
        origem = self._rect(x, y, 1, 1)
        rect = superficie.get_rect(topleft=origem.topleft)
        self.screen.blit(superficie, rect)
        self.areas_texto.append(rect)
        return superficie.get_height() / self.escala

    def _paragrafo(self, texto, x, y, largura, fonte="corpo", cor=None):
        """Quebra em linhas completas, sem revelar texto aos poucos."""
        font = self.fontes[fonte]
        linha = ""
        for palavra in texto.split():
            candidata = f"{linha} {palavra}".strip()
            if linha and font.size(candidata)[0] > self._px(largura):
                self._texto(linha, x, y, fonte, cor)
                y += font.get_linesize() / self.escala + 3
                linha = palavra
            else:
                linha = candidata
        if linha:
            self._texto(linha, x, y, fonte, cor)
            y += font.get_linesize() / self.escala + 3
        return y

    def _painel(self, rect, cor=(9, 19, 29, 238), borda=(66, 86, 98)):
        painel = pg.Surface(rect.size, pg.SRCALPHA)
        pg.draw.rect(painel, cor, painel.get_rect(), border_radius=self._px(12))
        self.screen.blit(painel, rect)
        pg.draw.rect(self.screen, borda, rect, self._px(1), self._px(12))

    def _email(self, cena, nome):
        self._painel(self._rect(295, 153, 1010, 434), borda=(163, 125, 68))
        self._texto("CAIXA DE ENTRADA  /  MENSAGEM 01", 325, 179, "marca", self.COR_DESTAQUE)
        self._texto("Nova política: uso de IA suspenso", 325, 225, "email_titulo")
        self._texto(f"Diretoria  >  {nome or 'Você'}  |  Hoje, 08:03", 325, 276, "pequena", self.COR_SUAVE)
        pg.draw.line(self.screen, (61, 79, 88), self._rect(325, 318, 1, 1).topleft,
                     self._rect(1275, 318, 1, 1).topleft, self._px(1))
        y = 341
        for i, texto in enumerate(cena.mensagem):
            y = self._paragrafo(texto, 325, y, 950, "email",
                                self.COR_DESTAQUE if i == 0 else self.COR_TEXTO) + 10

    def _botoes(self, ultimo_trecho):
        continuar = "Começar a jogar" if ultimo_trecho else "Continuar  >"
        for rect, label, destaque in ((self.botao_avancar, continuar, False),
                                      (self.botao_pular, "Pular introdução", True)):
            hover = rect.collidepoint(pg.mouse.get_pos())
            pg.draw.rect(self.screen, (54, 66, 78) if hover else (17, 30, 43), rect,
                         border_radius=self._px(8))
            pg.draw.rect(self.screen, self.COR_DESTAQUE if destaque else (100, 133, 145),
                         rect, self._px(2), self._px(8))
            superficie = self.fontes["botao"].render(label, True, self.COR_TEXTO)
            area = superficie.get_rect(center=rect.center)
            self.screen.blit(superficie, area)
            self.areas_texto.append(area)

    def draw(self, intro, nome="", status_audio="25%", transicao=0.0):
        self.areas_texto = []
        cena = intro.cena
        fracao = min(1.0, intro.tempo_cena / self.DURACAO_MOVIMENTO_FUNDO)
        self.screen.blit(self.fundos[cena.imagem], (-self._px(24 * fracao), -self._px(10 * fracao)))
        self.screen.blit(self.sombra, (0, 0))
        # Escurecimento inicial suave da imagem; legendas e comandos são imediatos.
        alpha = round(max(0, 1 - intro.tempo_cena / .4) * 210)
        if not intro.finalizada and alpha:
            self.fade.set_alpha(alpha)
            self.screen.blit(self.fade, (0, 0))
        self._painel(self._rect(36, 30, 1528, 66), (5, 14, 23, 215))
        self._texto("TRY // EXCEPT", 58, 49, "marca")
        indice = min(intro.indice + 1, len(intro.cenas))
        self._texto(f"CENA {indice:02d}/{len(intro.cenas):02d}   |   TEXTO {intro.indice_texto + 1:02d}/{len(cena.textos):02d}",
                    1110, 51, "pequena", self.COR_SUAVE)
        if cena.id == "email":
            self._email(cena, nome)
        self._painel(self._rect(48, 622, 1504, 166))
        self._texto(cena.titulo, 76, 640, "titulo", self.COR_DESTAQUE)
        self._paragrafo(intro.texto_atual, 76, 701, 1448)
        self._texto("CLIQUE ou ENTER / ESPAÇO: continuar   ESC: pular", 48, 819, "pequena", self.COR_SUAVE)
        self._texto(f"F10: som ({status_audio})   - / +: volume", 48, 849, "pequena", self.COR_SUAVE)
        self._botoes(intro.ultimo_trecho)
        barra = self._rect(48, 885, 1504, 3)
        pg.draw.rect(self.screen, (43, 61, 72), barra)
        pg.draw.rect(self.screen, self.COR_DESTAQUE,
                     (barra.x, barra.y, round(barra.width * intro.progresso), barra.height))
        if transicao > 0:
            self.fade.set_alpha(round(min(1.0, transicao) * 255))
            self.screen.blit(self.fade, (0, 0))
