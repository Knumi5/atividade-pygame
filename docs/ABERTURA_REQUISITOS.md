# Abertura narrativa - Try // Except

Base: main `a65b73f`, em 29/11/2026. Requisitos e testes escritos antes da
implementação. O usuário confirmou: o MP3 wakeup toca na abertura e faz uma
transição suave para a trilha atual quando começa a gameplay.

## Roteiro e fluxo

```mermaid
stateDiagram-v2
    Menu --> Acordar: Jogar com nome
    Acordar --> Email: tempo ou avançar
    Email --> Escritorio: tempo ou avançar
    Escritorio --> Transicao: fim ou avançar
    Acordar --> Transicao: pular
    Email --> Transicao: pular
    Transicao --> Gameplay: fade concluído
```

| Cena | Duração | Informação visual/narrativa |
| --- | --- | --- |
| 1 - Acordar | 7 s | Um novo expediente começa; antes, o protagonista só trabalhava com IA. |
| 2 - O e-mail | 12 s | A diretoria cancelou as assinaturas e proíbe IA; todas as tarefas passam a ser manuais. |
| 3 - O escritório | 7 s | Explorar os terminais, responder as tarefas e cumprimentar o chefe. |

Uma introdução completa dura 26 s. Enter/Espaço ou botão Avançar passa à
próxima cena; ESC ou botão Pular introdução encerra a sequência em qualquer
cena. Transição de saída: 600 ms de fade-out, seguidos do loop atual com
fade-in. A gameplay só é ativada depois que a trilha atual foi iniciada.

## Requisitos

| ID | Requisito |
| --- | --- |
| RF01 | Jogar com nome abre a história antes da gameplay; nova partida permite rever ou pular. |
| RF02 | Cenas ilustradas, legendas completas em português, e-mail legível e indicador de progresso. |
| RF03 | Avanço automático e manual; opção de pular visível e utilizável por teclado/mouse em todas as cenas. |
| RF04 | Utilizar o MP3 enviado sem editar seu conteúdo; não reiniciar entre cenas nem a cada quadro. |
| RF05 | Fazer transição suave para a trilha de escritório atual; nunca sobrepor as duas músicas. |
| RF06 | F10 e volume funcionam na abertura/transição; falta de MP3 ou dispositivo não impede jogar. |
| RF07 | Não movimentar jogador, atualizar chefe, consumir tempo, pontos ou chances durante a abertura/transição. |
| RF08 | Janela continua respondendo a fechar; teclas/cliques da abertura não viram ações da gameplay. |
| RNF01 | Separar roteiro/tempo, desenho, áudio e integração; não adicionar loops bloqueantes ou sleeps. |
| RNF02 | Carregar recursos fora do desenho; temporização por segundos; caminhos independentes do diretório atual. |
| RNF03 | Preservar minimapa, HUD, perguntas e trilha atual da equipe; commits coesos com validação. |

## Critérios de aceite e evidências previstas

| ID | Dado / quando / resultado esperado | Verificação |
| --- | --- | --- |
| CA01 | Nome válido + Jogar abre cena 1; nome vazio continua pedindo preenchimento. | Eventos do menu |
| CA02 | A sequência explica dependência de IA, proibição e tarefa manual antes do jogo. | Conteúdo e storyboard |
| CA03 | Sem entrada, as três cenas terminam por tempo e entram no jogo uma única vez. | Relógio controlado e delta longo |
| CA04 | Enter/Espaço ou Avançar muda somente uma cena; repetição automática de tecla é ignorada. | Eventos e limites |
| CA05 | ESC e Pular funcionam desde a primeira cena e entram na mesma transição do término natural. | Parâmetros em todas as cenas |
| CA06 | MP3 inicia uma vez; avançar/desenhar não reinicia áudio; fade de saída precede o loop atual. | Mixer simulado e arquivos reais |
| CA07 | Mesmo pulando imediatamente, a gameplay começa com loop atual iniciado e contadores iniciais intactos. | Integração e trilha de chamadas |
| CA08 | F10 e -/+ preservam volume/mudo na troca de música; faixa ausente ou áudio indisponível não trava. | Falhas e limites |
| CA09 | Esperar/avançar/pular não atualiza jogador, chefe, rodada ou pontuação; eventos não vazam. | Estado e fila de eventos |
| CA10 | QUIT continua encerrando em abertura e transição; ESC pula a cena em vez de fechar a janela. | Eventos reais |
| CA11 | Imagens e legendas cabem em 1600×900 e 960×540, com controles sempre visíveis. | Superfícies e revisão visual |
| CA12 | Nova partida, menu, ranking, HUD, minimapa, tarefas, chefe e derrota continuam funcionando. | Suíte de regressão |

## Diagnóstico da base

Antes de implementar a abertura: **182 aprovados, 4 falhas** na suíte existente.
Três falhas ainda esperam chefe em 30 s, mas a main passou a usar 20 s.
Uma exige exatamente 5 perguntas, mas a equipe ampliou o banco para 19.
Os testes serão alinhados a esses contratos atuais, mantendo as verificações
de limite, unicidade e preservação do estado.
