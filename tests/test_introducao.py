"""Aceite da abertura: escritos antes de src/introducao.py."""

import pygame as pg
import pytest


def sequencia():
    from src.introducao import Introducao
    return Introducao()


def test_roteiro_explica_a_historia_com_tres_cenas():
    from src.introducao import CENAS
    assert len(CENAS) == 3
    texto = " ".join(c.titulo + " " + " ".join(c.textos + c.mensagem) for c in CENAS).lower()
    assert "ia" in texto and "proibido" in texto and "manualmente" in texto
    assert all(len(c.textos) == 2 for c in CENAS)


@pytest.mark.parametrize("segundos", [8, 26, 600])
def test_tempo_nao_avanca_texto_ou_cena(segundos):
    intro = sequencia()
    intro.atualizar(segundos)
    assert intro.indice == 0 and intro.indice_texto == 0
    assert not intro.finalizada and intro.progresso == 0


def test_delta_longo_nao_termina_e_delta_negativo_nao_regride():
    intro = sequencia()
    intro.atualizar(-5)
    assert intro.indice == 0 and intro.tempo_cena == 0
    intro.atualizar(1000)
    assert not intro.finalizada and intro.indice == 0


@pytest.mark.parametrize("indice", [0, 1, 2])
def test_pular_funciona_em_todas_as_cenas(indice):
    intro = sequencia()
    for _ in range(sum(len(c.textos) for c in intro.cenas[:indice])):
        intro.avancar()
    intro.pular()
    assert intro.finalizada
    intro.pular()
    assert intro.finalizada


def test_cada_comando_avanca_so_um_texto_e_cena_muda_depois_do_ultimo():
    intro = sequencia()
    intro.atualizar(2)
    intro.avancar()
    assert intro.indice == 0 and intro.indice_texto == 1 and intro.tempo_cena == 2
    intro.avancar()
    assert intro.indice == 1 and intro.indice_texto == 0 and intro.tempo_cena == 0
    assert not intro.finalizada


def test_progresso_depende_da_leitura_e_nao_do_tempo():
    intro = sequencia()
    intro.atualizar(600)
    assert intro.progresso == 0
    intro.avancar()
    assert intro.progresso == pytest.approx(1 / 6)
    intro.atualizar(600)
    assert intro.progresso == pytest.approx(1 / 6)
    for _ in range(5):
        intro.avancar()
    assert intro.finalizada and intro.progresso == 1


def test_pular_preserva_o_quadro_atual_para_fade_sem_trocar_a_arte():
    intro = sequencia()
    intro.atualizar(2)
    cena, tempo = intro.cena, intro.tempo_cena
    intro.pular()
    assert intro.finalizada and intro.cena is cena and intro.tempo_cena == tempo


def test_nova_abertura_reinicia_a_historia_e_pode_ser_pulada_novamente(game):
    abrir(game)
    game.pular_introducao()
    quadro(game, .6)
    abrir(game)
    assert game.introducao.indice == 0 and not game.introducao.finalizada
    game.pular_introducao()
    quadro(game, .6)
    assert game.estado == "jogando"


def abrir(game):
    game.iniciar_introducao("layout_1")
    pg.event.clear()


def quadro(game, segundos):
    game.delta_time = round(segundos * 1000)
    game.update()


def tecla(key, **kwargs):
    return pg.event.Event(pg.KEYDOWN, key=key, unicode="", **kwargs)


def test_menu_inicia_abertura_em_vez_de_gameplay(game):
    game.estado = "menu"
    game.tela_inicial.nome = "Ricardo"
    game.tela_inicial.selecionada = game.tela_inicial.opcoes.index("Jogar")
    game.tela_inicial.confirmar()
    assert game.estado == "introducao" and game.introducao.indice == 0
    assert pg.mouse.get_visible()


def test_nome_vazio_continua_no_menu(game):
    game.estado = "menu"
    game.tela_inicial.nome = " "
    game.tela_inicial.selecionada = game.tela_inicial.opcoes.index("Jogar")
    game.tela_inicial.confirmar()
    assert game.estado == "menu" and game.tela_inicial.digitando


@pytest.mark.parametrize("key", [pg.K_RETURN, pg.K_SPACE])
def test_avancar_consumido_sem_acao_de_gameplay(game, key, monkeypatch):
    abrir(game)
    monkeypatch.setattr(game.player, "interagir_tarefa", lambda: pytest.fail("Evento vazou"))
    pg.event.post(tecla(key))
    game.check_events()
    assert game.introducao.indice == 0 and game.introducao.indice_texto == 1 and game.estado == "introducao"
    pg.event.post(tecla(key, repeat=True))
    game.check_events()
    assert game.introducao.indice_texto == 1


@pytest.mark.parametrize("indice", [0, 1, 2])
def test_esc_pula_sem_fechar_a_janela(game, indice, monkeypatch):
    abrir(game)
    for _ in range(sum(len(c.textos) for c in game.introducao.cenas[:indice])):
        game.introducao.avancar()
    monkeypatch.setattr(game, "sair", lambda: pytest.fail("ESC não deve sair na intro"))
    pg.event.post(tecla(pg.K_ESCAPE))
    game.check_events()
    assert game.estado == "transicao_abertura"
    quadro(game, .6)
    assert game.estado == "jogando"
    assert game.chances == 5 and game.pontos == 0 and game.tempo_boss == 0
    assert game.tempo_restante == game.tempo_limite_rodada


def test_abertura_nao_atualiza_jogador_chefe_ou_relogios(game, monkeypatch):
    abrir(game)
    antes = (game.player.pos, game.tempo_restante, game.tempo_boss, game.chances, game.pontos)
    monkeypatch.setattr(game.player, "update", lambda: pytest.fail("Movimento na intro"))
    monkeypatch.setattr(game, "atualizar_boss", lambda _: pytest.fail("Chefe na intro"))
    quadro(game, 600)
    assert game.estado == "introducao" and game.introducao.indice == 0
    assert antes == (game.player.pos, game.tempo_restante, game.tempo_boss, game.chances, game.pontos)


def test_so_ultimo_comando_inicia_transicao_uma_vez(game, monkeypatch):
    calls = []
    abrir(game)
    monkeypatch.setattr(game.audio, "iniciar_partida", lambda **kw: calls.append(kw))
    quadro(game, 600)
    assert game.estado == "introducao" and calls == []
    for _ in range(6):
        pg.event.post(tecla(pg.K_RETURN))
        game.check_events()
    assert game.estado == "transicao_abertura" and calls == []
    quadro(game, .6)
    assert game.estado == "jogando" and len(calls) == 1
    quadro(game, .016)
    assert len(calls) == 1


def test_botao_avancar_e_pular_recebem_click(game):
    abrir(game)
    renderer = game.renderizador_introducao
    pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=renderer.botao_avancar.center))
    game.check_events()
    assert game.introducao.indice == 0 and game.introducao.indice_texto == 1
    pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=renderer.botao_pular.center))
    game.check_events()
    assert game.estado == "transicao_abertura"


@pytest.mark.parametrize("indice", [0, 1, 2])
@pytest.mark.parametrize("pos", [(100, 300), (450, 350), (700, 735)])
def test_clique_em_arte_email_ou_dialogo_avanca_um_trecho(game, indice, pos):
    abrir(game)
    for _ in range(sum(len(c.textos) for c in game.introducao.cenas[:indice])):
        game.introducao.avancar()
    pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos))
    game.check_events()
    assert game.introducao.indice == indice and game.introducao.indice_texto == 1


def test_outros_botoes_do_mouse_nao_avancam_leitura(game):
    abrir(game)
    for button in (2, 3):
        pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN, button=button, pos=(500, 500)))
    game.check_events()
    assert game.introducao.indice == 0 and game.introducao.indice_texto == 0


def test_fila_de_skip_e_interacao_nao_abre_tarefa(game, monkeypatch):
    abrir(game)
    monkeypatch.setattr(game.player, "interagir_tarefa", lambda: pytest.fail("Clique da abertura vazou"))
    for key in (pg.K_ESCAPE, pg.K_e, pg.K_RETURN):
        pg.event.post(tecla(key))
    game.check_events()
    assert game.estado == "transicao_abertura" and not game.em_tarefa


@pytest.mark.parametrize("transicao", [False, True])
def test_quit_responde_durante_abertura(game, transicao, monkeypatch):
    abrir(game)
    if transicao:
        game.pular_introducao()
    def sair():
        raise SystemExit
    monkeypatch.setattr(game, "sair", sair)
    pg.event.post(pg.event.Event(pg.QUIT))
    with pytest.raises(SystemExit):
        game.check_events()


@pytest.mark.parametrize("tamanho", [(1600, 900), (960, 540)])
def test_arte_e_textos_cabem_e_recursos_nao_recarregam(game, monkeypatch, tamanho):
    from src.introducao import Introducao
    from src.renderizador_introducao import RenderizadorIntroducao
    surface = pg.Surface(tamanho)
    renderer = RenderizadorIntroducao(surface)
    intro = Introducao()
    for _ in range(6):
        renderer.draw(intro)
        assert surface.get_rect().contains(renderer.botao_pular)
        assert surface.get_rect().contains(renderer.botao_avancar)
        assert all(surface.get_rect().contains(r) for r in renderer.areas_texto)
        intro.avancar()
    monkeypatch.setattr(pg.image, "load", lambda *_: pytest.fail("Imagem carregada no quadro"))
    renderer.draw(Introducao())


def test_recursos_reais_da_abertura_existem():
    from src.settings import CAMINHO_ABERTURA, PASTA_ABERTURA
    assert CAMINHO_ABERTURA.is_file()
    assert (PASTA_ABERTURA / "acordar.jpg").is_file()
    assert (PASTA_ABERTURA / "escritorio.jpg").is_file()
