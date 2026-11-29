"""Aceite da abertura: escritos antes de src/introducao.py."""
import copy
from pathlib import Path

import pygame as pg
import pytest


def sequencia():
    from src.introducao import Introducao
    return Introducao()


def test_roteiro_explica_a_historia_com_tres_cenas():
    from src.introducao import CENAS
    assert len(CENAS) == 3
    texto = " ".join(c.titulo + " " + " ".join(c.textos) for c in CENAS).lower()
    assert "ia" in texto and "proibido" in texto and "manualmente" in texto
    assert sum(c.duracao for c in CENAS) == 26


def test_tempo_percorre_cenas_sem_perder_sobra():
    intro = sequencia()
    intro.atualizar(8)
    assert intro.indice == 1 and intro.tempo_cena == pytest.approx(1)
    intro.atualizar(18)
    assert intro.finalizada and intro.progresso == 1
    intro.atualizar(999)
    assert intro.finalizada


def test_delta_longo_termina_e_delta_negativo_nao_regride():
    intro = sequencia()
    intro.atualizar(-5)
    assert intro.indice == 0 and intro.tempo_cena == 0
    intro.atualizar(1000)
    assert intro.finalizada


@pytest.mark.parametrize("indice", [0, 1, 2])
def test_pular_funciona_em_todas_as_cenas(indice):
    intro = sequencia()
    for _ in range(indice):
        intro.avancar()
    intro.pular()
    assert intro.finalizada
    intro.pular()
    assert intro.finalizada


def test_avanco_manual_reinicia_apenas_tempo_da_proxima_cena():
    intro = sequencia()
    intro.atualizar(2)
    intro.avancar()
    assert intro.indice == 1 and intro.tempo_cena == 0
    assert not intro.finalizada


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
    assert game.introducao.indice == 1 and game.estado == "introducao"
    pg.event.post(tecla(key, repeat=True))
    game.check_events()
    assert game.introducao.indice == 1


@pytest.mark.parametrize("indice", [0, 1, 2])
def test_esc_pula_sem_fechar_a_janela(game, indice, monkeypatch):
    abrir(game)
    for _ in range(indice):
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
    quadro(game, 15)
    assert antes == (game.player.pos, game.tempo_restante, game.tempo_boss, game.chances, game.pontos)


def test_fim_natural_e_pulo_entram_pela_mesma_transicao(game, monkeypatch):
    calls = []
    abrir(game)
    monkeypatch.setattr(game.audio, "iniciar_partida", lambda **kw: calls.append(kw))
    quadro(game, 26)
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
    assert game.introducao.indice == 1
    pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=renderer.botao_pular.center))
    game.check_events()
    assert game.estado == "transicao_abertura"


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
    for _ in range(3):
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
