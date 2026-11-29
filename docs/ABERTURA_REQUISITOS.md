# Abertura narrativa - leitura no ritmo do jogador

Atualização de 29/11/2026 sobre a main `67ba65c`. O avanço automático do
PR #5 foi substituído por leitura manual, conforme a nova solicitação.
Requisitos e testes desta alteração foram registrados antes da implementação
em [LEITURA_MANUAL.md](LEITURA_MANUAL.md).

## Roteiro e fluxo

```mermaid
stateDiagram-v2
    direction TB
    Menu --> Acordar: Jogar com nome
    Acordar --> Email: continuar os dois trechos
    Email --> Escritorio: continuar os dois trechos
    Escritorio --> Transicao: Começar a jogar
    Acordar --> Transicao: Pular
    Email --> Transicao: Pular
    Transicao --> Gameplay: fade de 600 ms
```

| Cena | Leitura | Informação |
| --- | --- | --- |
| Despertar | Dois trechos, sem prazo | O protagonista só trabalhava com IA. |
| E-mail | Mensagem completa + dois trechos, sem prazo | A empresa proíbe IA e exige tarefas manuais. |
| Escritório | Dois trechos, sem prazo | Resolver tarefas e cumprimentar o chefe. |

Cada texto aparece inteiro e permanece até o jogador agir. Clique esquerdo
na imagem, no e-mail, no diálogo ou em Continuar passa um trecho. Enter e
Espaço fazem o mesmo. O último trecho oferece Começar a jogar. ESC ou
Pular introdução pula tudo em qualquer cena.

## Requisitos e critérios de aceite

| ID | Condição aprovada |
| --- | --- |
| LM01 | Esperar, inclusive por minutos, não muda o trecho nem inicia a gameplay. |
| LM02 | Cada comando avança exatamente um trecho; após o último, muda de cena. |
| LM03 | Clique na arte, no e-mail, na caixa de texto ou em Continuar funciona. |
| LM04 | E-mail completo permanece legível durante seus dois trechos. |
| LM05 | Repetição automática de tecla e outros botões do mouse não adiantam a leitura. |
| LM06 | ESC e Pular têm prioridade; conservam a transição de 600 ms. |
| LM07 | Barra acompanha trechos percorridos, sem correr enquanto a pessoa lê. |
| LM08 | wakeup toca em loop, sem reiniciar por trecho; troca suave para a trilha atual ao concluir/pular. |
| LM09 | Jogador, chefe e cronômetros ficam pausados; áudio, janela, reinício e demais telas continuam funcionando. |

## Storyboard atual

![Despertar aguardando clique](abertura/cena_01.jpg)

![E-mail aguardando clique, com a mensagem completa](abertura/cena_02.jpg)

![Último trecho com botão Começar a jogar](abertura/cena_03.jpg)

## Validação

**232 testes aprovados**, sem falhas ou exclusões. Os 46 cenários dirigidos
de abertura/áudio reproduziram antes 23 falhas e 23 aprovações, validando a
mudança de contrato. Esperas de dez minutos simulados não mudam o trecho.

Foram conferidos cliques nas três cenas, Enter/Espaço, teclas repetidas,
clique direito, skip, reinício, QUIT, ausência de áudio, MP3 real e troca de
música. Capturas revisadas; textos e controles continuam cabendo em
1600×900 e 960×540. A janela do jogo permanece em 1600×900.

O MP3 fornecido segue com bytes idênticos ao anexo. A música agora repete
para acompanhar uma leitura sem duração máxima; F10 e -/+ continuam ativos.
A prévia anterior de 28,6 s descreve a versão automática do PR #5 e não
representa a duração desta versão manual.

Ambiente: Python 3.12.14, Pygame 2.6.1, pytest 9.2.0 e SDL dummy. Conferir
som audível e controles físicos na máquina da apresentação.

## Responsabilidades e execução

| Módulo | Responsabilidade |
| --- | --- |
| src/introducao.py | Cenas, mensagem do e-mail, trechos e progresso manual |
| src/renderizador_introducao.py | Imagens em cache, texto integral, botões e animação independente da leitura |
| src/audio.py | MP3 em loop, mudo/volume e troca com fades |
| src/jogo.py | Eventos, skip prioritário, transição e início íntegro da gameplay |
| src/tela_inicial.py | Nome válido e entrada na introdução |

Para testar: `python -m pytest -q`. Para jogar: `python main.py`.
Escolha Jogar e leia no seu ritmo. A API `Game.iniciar_jogo` mantém o início
direto dos testes; o menu usa `Game.iniciar_introducao`.

As artes e os prompts estão em `assets/imagens/abertura/README.md`.
Minimapa, HUD, perguntas, trilha atual e regras de gameplay foram preservados.
