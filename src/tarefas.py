"""Perguntas e regras de resposta, independentes da janela do Pygame."""
import random

LIMITE_RESPOSTA = 40

PERGUNTAS = (
    {"id": "q01", "enunciado": "Qual função exibe mensagens no console em Python?", "resposta": "print"},
    {"id": "q02", "enunciado": "Qual palavra-chave inicia uma condição em Python?", "resposta": "if"},
    {"id": "q03", "enunciado": "Qual palavra-chave define uma função em Python?", "resposta": "def"},
    {"id": "q04", "enunciado": "Qual função retorna a quantidade de elementos de uma lista?", "resposta": "len"},
    {"id": "q05", "enunciado": "Qual palavra-chave percorre os itens de uma sequência em Python?", "resposta": "for"},
    {"id": "q06", "enunciado": "Complete o código: ___ i in range(len(lista)):", "resposta": "for"},
    {"id": "q07", "enunciado": "Qual função lê um texto digitado pelo usuário no teclado em Python?", "resposta": "input"},
    {"id": "q08", "enunciado": "Qual palavra-chave cria um laço que repete enquanto uma condição for verdadeira?", "resposta": "while"},
    {"id": "q09", "enunciado": "Qual palavra-chave encerra um laço de repetição imediatamente?", "resposta": "break"},
    {"id": "q11", "enunciado": "Qual palavra-chave devolve um valor ao final de uma função?", "resposta": "return"},
    {"id": "q12", "enunciado": "Qual palavra-chave executa o bloco alternativo quando um if é falso?", "resposta": "else"},
    {"id": "q13", "enunciado": "Qual palavra-chave testa uma nova condição após um if falso (else if)?", "resposta": "elif"},
    {"id": "q14", "enunciado": "Qual palavra-chave traz módulos ou bibliotecas para o código em Python?", "resposta": "import"},
    {"id": "q15", "enunciado": "Qual palavra-chave define uma classe em Python?", "resposta": "class"},
    {"id": "q16", "enunciado": "Qual palavra-chave captura erros junto com try em Python?", "resposta": "except"},
    {"id": "q17", "enunciado": "Qual função gera uma sequência numérica muito usada com for?", "resposta": "range"},
    {"id": "q18", "enunciado": "Qual função converte um texto numérico como '10' para número inteiro?", "resposta": "int"},
    {"id": "q19", "enunciado": "Qual função converte um valor para texto (string) em Python?", "resposta": "str"},
    {"id": "q20", "enunciado": "Qual valor booleano representa verdadeiro em Python?", "resposta": "true"},
)


def normalizar_resposta(texto):
    """Remove espaços externos e ignora diferença entre maiúsculas e minúsculas."""
    return texto.strip().lower()


def validar_resposta(pergunta, resposta):
    """Compara a resposta sem alterar os dados da pergunta ou a pontuação."""
    return normalizar_resposta(resposta) == normalizar_resposta(pergunta["resposta"])


def distribuir_perguntas(terminais):
    """Associa perguntas aos terminais da rodada, sem repetir antes de usar o banco.

    O resultado é guardado pelo jogo até a rodada acabar. Assim, cancelar e
    reabrir um terminal não troca sua pergunta. Se houver mais de cinco
    terminais, o banco é reutilizado sem limitar a quantidade de tarefas.
    """
    perguntas = list(PERGUNTAS)
    random.shuffle(perguntas)
    return {
        terminal: perguntas[indice % len(perguntas)]
        for indice, terminal in enumerate(sorted(terminais))
    }
