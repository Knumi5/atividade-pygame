"""Roteiro e relógio da abertura, independentes do desenho e do áudio."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Cena:
    id: str
    titulo: str
    textos: tuple[str, ...]
    duracao: float
    imagem: str


CENAS = (
    Cena(
        "acordar", "Mais um dia. O mesmo atalho?",
        ("Até ontem, você só trabalhava com inteligência artificial.",
         "Acordar. Pedir à IA. Copiar a resposta. Repetir."),
        7.0, "acordar.jpg",
    ),
    Cena(
        "email", "Uma mensagem muda tudo.",
        ("A partir de hoje, o uso de IA está proibido.",
         "A empresa cancelou as assinaturas de inteligência artificial.",
         "Todas as tarefas deverão ser programadas manualmente.",
         "O chefe passará pelo escritório para acompanhar seu trabalho."),
        12.0, "acordar.jpg",
    ),
    Cena(
        "escritorio", "Agora, o código é seu.",
        ("Encontre os terminais e resolva as tarefas antes do tempo acabar.",
         "Quando o chefe chegar, aproxime-se e pressione F para cumprimentá-lo."),
        7.0, "escritorio.jpg",
    ),
)


class Introducao:
    """Avança por duração ou comando, conservando sobras entre cenas."""

    def __init__(self, cenas=CENAS):
        self.cenas = tuple(cenas)
        if not self.cenas or any(c.duracao <= 0 for c in self.cenas):
            raise ValueError("A introdução exige cenas com duração positiva.")
        self.indice = 0
        self.tempo_cena = 0.0
        self._finalizada = False
        self._duracao_total = sum(c.duracao for c in self.cenas)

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
        passado = sum(c.duracao for c in self.cenas[:self.indice])
        return (passado + self.tempo_cena) / self._duracao_total

    def atualizar(self, segundos):
        if self.finalizada or not math.isfinite(segundos) or segundos <= 0:
            return
        self.tempo_cena += segundos
        while not self.finalizada and self.tempo_cena + 1e-9 >= self.cena.duracao:
            sobra = max(0.0, self.tempo_cena - self.cena.duracao)
            self.avancar()
            if not self.finalizada:
                self.tempo_cena = sobra

    def avancar(self):
        if not self.finalizada:
            if self.indice + 1 < len(self.cenas):
                self.indice += 1
                self.tempo_cena = 0.0
            else:
                self._finalizada = True
                self.tempo_cena = min(self.tempo_cena, self.cena.duracao)

    def pular(self):
        # Conserva a cena e a posição visual durante o fade de saída.
        self._finalizada = True
