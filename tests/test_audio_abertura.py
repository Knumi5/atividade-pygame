"""Contrato de música da abertura e transição para o loop existente."""
from pathlib import Path

import pygame as pg
import pytest


class Musica:
    def __init__(self):
        self.calls = []
        self.busy = False
        self.volume = 1

    def load(self, path):
        self.calls.append(("load", Path(path).name))
        self.volume = 1

    def play(self, loops, **kw):
        self.calls.append(("play", loops, kw))
        self.busy = True

    def get_busy(self):
        return self.busy

    def stop(self):
        self.calls.append(("stop",))
        self.busy = False

    def fadeout(self, milliseconds):
        self.calls.append(("fadeout", milliseconds))

    def set_volume(self, value):
        self.volume = value


class Efeito:
    def set_volume(self, value):
        self.volume = value

    def play(self):
        pass


class Mixer:
    def __init__(self):
        self.music = Musica()

    def get_init(self):
        return True

    def Sound(self, _path):
        return Efeito()


def test_mp3_em_loop_sem_reiniciar_e_fade_antes_da_gameplay():
    from src.audio import AudioManager
    mixer = Mixer()
    audio = AudioManager(mixer)
    assert audio.iniciar_introducao()
    audio.preparar_transicao(600)
    audio.iniciar_partida(fade_ms=600)
    calls = mixer.music.calls
    assert [c for c in calls if c[0] == "load"] == [
        ("load", "escritorio_loop.wav"), ("load", "wakeup.mp3"), ("load", "escritorio_loop.wav")]
    assert calls.index(("fadeout", 600)) < calls.index(("play", -1, {"fade_ms": 600}))
    assert ("play", -1, {}) in calls
    antes = list(calls)
    audio.iniciar_trilha()
    assert mixer.music.calls == antes


def test_mudo_e_volume_sobrevivem_a_load_e_transicao():
    from src.audio import AudioManager
    mixer = Mixer()
    audio = AudioManager(mixer)
    audio.ajustar_volume(.15)
    audio.alternar_mudo()
    audio.iniciar_introducao()
    assert mixer.music.volume == 0
    audio.preparar_transicao(600)
    audio.iniciar_partida(fade_ms=600)
    assert mixer.music.volume == 0
    audio.alternar_mudo()
    assert mixer.music.volume == pytest.approx(.4)


@pytest.mark.parametrize("erro", [FileNotFoundError("ausente"), pg.error("MP3 inválido")])
def test_mp3_falha_mas_trilha_atual_continua_disponivel(erro):
    from src.audio import AudioManager
    mixer = Mixer()
    load = mixer.music.load
    def carregar(path):
        if Path(path).name == "wakeup.mp3":
            raise erro
        load(path)
    mixer.music.load = carregar
    audio = AudioManager(mixer)
    assert audio.iniciar_introducao() is False
    assert audio.disponivel
    audio.preparar_transicao(600)
    audio.iniciar_partida(fade_ms=600)
    assert mixer.music.calls[-1] == ("play", -1, {"fade_ms": 600})


def test_sem_dispositivo_abertura_e_transicao_nao_levantam_excecao():
    from src.audio import AudioManager
    class SemAudio(Mixer):
        def get_init(self):
            return None
        def init(self):
            raise pg.error("sem dispositivo")
    audio = AudioManager(SemAudio())
    assert not audio.iniciar_introducao()
    audio.preparar_transicao(600)
    audio.iniciar_partida(fade_ms=600)


def test_mp3_real_carrega_e_entrega_para_o_loop(game):
    from src.settings import CAMINHO_ABERTURA, CAMINHO_TRILHA
    assert game.audio.iniciar_introducao()
    assert game.audio.faixa_atual == CAMINHO_ABERTURA
    assert pg.mixer.music.get_busy()
    game.audio.preparar_transicao(600)
    game.audio.iniciar_partida(fade_ms=600)
    assert game.audio.faixa_atual == CAMINHO_TRILHA
    assert pg.mixer.music.get_busy()


def test_volume_e_mudo_funcionam_na_abertura_e_transicao(game):
    game.iniciar_introducao("layout_1")
    for key in (pg.K_PLUS, pg.K_F10):
        pg.event.post(pg.event.Event(pg.KEYDOWN, key=key, unicode=""))
    game.check_events()
    assert game.audio.volume == pytest.approx(.30) and game.audio.mudo
    game.pular_introducao()
    pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_MINUS, unicode=""))
    game.check_events()
    assert game.audio.volume == pytest.approx(.25)


def test_update_e_draw_nao_recarregam_musica(game, monkeypatch):
    game.iniciar_introducao("layout_1")
    def proibido(*_args, **_kwargs):
        pytest.fail("Música reiniciada no quadro")
    monkeypatch.setattr(pg.mixer.music, "load", proibido)
    monkeypatch.setattr(pg.mixer.music, "play", proibido)
    for _ in range(3):
        game.delta_time = 16
        game.update()
        game.draw()
