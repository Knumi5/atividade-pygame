# Abertura no ritmo do leitor

Solicitação de 29/11/2026: passar os trechos por clique, como em uma visual
novel, para permitir leitura sem limite de tempo. Critérios registrados
antes de alterar a implementação.

| ID | Critério de aceite |
| --- | --- |
| LM01 | Esperar, inclusive por vários minutos, não troca o texto ou a cena. |
| LM02 | Cada clique esquerdo, Enter ou Espaço avança exatamente um trecho. |
| LM03 | Clique na imagem, na caixa de texto, no e-mail ou em Continuar funciona. |
| LM04 | O e-mail completo fica visível durante seus dois trechos; o último trecho da cena leva à próxima. |
| LM05 | Repetição automática de tecla e outros botões do mouse não adiantam a leitura. |
| LM06 | ESC e Pular introdução conservam prioridade e pulam tudo com a transição atual. |
| LM07 | A barra representa trechos percorridos e não corre enquanto a pessoa lê. |
| LM08 | wakeup toca em loop durante a leitura; a trilha da gameplay começa somente ao concluir/pular. |
| LM09 | Abertura não movimenta o jogador nem consome chances/tempo; fechar janela, áudio e reinício continuam funcionando. |

São três cenas com dois trechos de narração cada. Cada trecho aparece inteiro,
sem animação de digitação ou prazo. O movimento discreto do fundo é apenas
visual. O botão do último trecho indica Começar a jogar.

Roteiro, artes, história e fade de saída de 600 ms permanecem. Os tempos do
storyboard/vídeo anteriores descrevem a versão automática, substituída por
esta leitura manual.

## Resultado

- Antes de alterar a implementação: 23 falhas e 23 aprovações nos 46 cenários
  dirigidos de abertura/áudio.
- Depois: **232 testes aprovados** na suíte completa, sem exclusões.
- Esperas de 600 s simuladas em textos e nas três cenas não mudam a leitura.
- Capturas atualizadas e revisadas em `docs/abertura/`. O renderizador continua
  verificado em 1600×900 e 960×540.
