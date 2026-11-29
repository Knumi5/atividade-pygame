"""Roteiro de leitura manual; o relógio serve apenas à animação do fundo."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Cena:
    id: str
    titulo: str
    textos: tuple[str, ...]
    imagem: str
    mensagem: tuple[str, ...] = ()


CENAS = (
    Cena(
        "acordar", "Mais um dia. O mesmo atalho?",
        ("Até ontem, você só trabalhava com inteligência artificial.",
         "Acordar. Pedir à IA. Copiar a resposta. Repetir."),
        "acordar.jpg",
    ),
    Cena(
        "email", "Uma mensagem muda tudo.",
        ("Você leu duas vezes. Não havia nenhum erro na mensagem.",
         "Hoje, nenhum prompt vai fazer o trabalho por você."),
        "acordar.jpg",
        ("A partir de hoje, o uso de IA está proibido.",
         "A empresa cancelou as assinaturas de inteligência artificial.",
         "Todas as tarefas deverão ser programadas manualmente.",
         "O chefe passará pelo escritório para acompanhar seu trabalho."),
    ),
    Cena(
        "escritorio", "Agora, o código é seu.",
        ("Encontre os terminais e resolva as tarefas antes do tempo acabar.",
         "Quando o chefe chegar, aproxime-se e pressione F para cumprimentá-lo."),
        "escritorio.jpg",
    ),
)


class Introducao:
    """Avança um trecho por comando; esperar nunca muda a leitura."""

    def __init__(self, cenas=CENAS):
        self.cenas = tuple(cenas)
        if not self.cenas or any(not c.textos for c in self.cenas):
            raise ValueError("A introdução exige cenas com trechos de leitura.")
        self.indice = 0
        self.indice_texto = 0
        self.tempo_cena = 0.0
        self._finalizada = False
        self._total_trechos = sum(len(c.textos) for c in self.cenas)

    @property
    def finalizada(self):
        return self._finalizada

    @property
    def cena(self):
        return self.cenas[min(self.indice, len(self.cenas) - 1)]

    @property
    def progresso(self):
        if self.finalizada:
            return 1.0
        anteriores = sum(len(c.textos) for c in self.cenas[:self.indice])
        return (anteriores + self.indice_texto) / self._total_trechos

    @property
    def texto_atual(self):
        return self.cena.textos[self.indice_texto]

    @property
    def ultimo_trecho(self):
        return (self.indice == len(self.cenas) - 1
                and self.indice_texto == len(self.cena.textos) - 1)

    def atualizar(self, segundos):
        if self.finalizada or not math.isfinite(segundos) or segundos <= 0:
            return
        self.tempo_cena += segundos

    def avancar(self):
        if not self.finalizada:
            if self.indice_texto + 1 < len(self.cena.textos):
                self.indice_texto += 1
            elif self.indice + 1 < len(self.cenas):
                self.indice += 1
                self.indice_texto = 0
                self.tempo_cena = 0.0
            else:
                self._finalizada = True

    def pular(self):
        # Conserva a cena e a posição visual durante o fade de saída.
        self._finalizada = True
