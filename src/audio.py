"""Áudio da partida: carregamento único, volume e degradação sem dispositivo."""
import pygame as pg

if __package__:
    from .settings import CAMINHO_TRILHA, CAMINHO_SUSTO, CAMINHO_ABERTURA, VOLUME_INICIAL
else:
    from settings import CAMINHO_TRILHA, CAMINHO_SUSTO, CAMINHO_ABERTURA, VOLUME_INICIAL


class AudioManager:
    def __init__(self, mixer=None):
        self.mixer = pg.mixer if mixer is None else mixer
        self.volume = VOLUME_INICIAL
        self.mudo = False
        self.disponivel = False
        self.susto_tocado = False
        self.susto = None
        self.erro = ""
        self.faixa_atual = None
        self._transicao_pendente = False
        try:
            if not self.mixer.get_init():
                self.mixer.init()
            self.mixer.music.load(str(CAMINHO_TRILHA))
            self.faixa_atual = CAMINHO_TRILHA
            self.susto = self.mixer.Sound(str(CAMINHO_SUSTO))
            self.disponivel = True
            self._aplicar_volume()
        except (pg.error, OSError) as exc:
            self.erro = str(exc)

    def _aplicar_volume(self):
        if self.disponivel:
            volume = 0.0 if self.mudo else self.volume
            self.mixer.music.set_volume(volume)
            self.susto.set_volume(volume)

    def ajustar_volume(self, variacao):
        self.volume = max(0.0, min(1.0, self.volume + variacao))
        self._aplicar_volume()

    def alternar_mudo(self):
        self.mudo = not self.mudo
        self._aplicar_volume()

    def _carregar_musica(self, caminho):
        """Troca o único stream e restaura o volume que load pode redefinir."""
        try:
            self.mixer.music.stop()
            self.mixer.music.load(str(caminho))
            self.faixa_atual = caminho
            self._aplicar_volume()
            return True
        except (pg.error, OSError) as exc:
            self.erro = str(exc)
            self.faixa_atual = None
            return False

    def _tocar_musica(self, repeticoes, fade_ms=0):
        try:
            if fade_ms:
                self.mixer.music.play(repeticoes, fade_ms=fade_ms)
            else:
                self.mixer.music.play(repeticoes)
            return True
        except (pg.error, OSError) as exc:
            self.erro = str(exc)
            return False

    def iniciar_introducao(self):
        """Mantém wakeup em loop durante a leitura; falhar não desativa a trilha."""
        self._transicao_pendente = False
        if not self.disponivel or not self._carregar_musica(CAMINHO_ABERTURA):
            return False
        return self._tocar_musica(-1)

    def preparar_transicao(self, duracao_ms):
        """Agenda o fade-out; o relógio do Game cuida da espera sem bloquear."""
        if self.disponivel:
            self._transicao_pendente = True
            try:
                self.mixer.music.fadeout(duracao_ms)
            except pg.error as exc:
                self.erro = str(exc)

    def iniciar_partida(self, fade_ms=0):
        self.susto_tocado = False
        if self._transicao_pendente:
            self.mixer.music.stop()
            self._transicao_pendente = False
        return self.iniciar_trilha(fade_ms=fade_ms)

    def iniciar_trilha(self, fade_ms=0):
        if not self.disponivel:
            return False
        if self.faixa_atual != CAMINHO_TRILHA and not self._carregar_musica(CAMINHO_TRILHA):
            return False
        if not self.mixer.music.get_busy():
            return self._tocar_musica(-1, fade_ms=fade_ms)
        return True

    def tocar_susto(self):
        if self.susto_tocado:
            return
        self.susto_tocado = True
        if self.disponivel:
            self.mixer.music.stop()
            self.susto.play()

    def encerrar(self):
        if self.disponivel:
            self.mixer.music.stop()
