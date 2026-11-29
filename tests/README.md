# Testes

Na raiz, com as dependências instaladas: `python -m pytest -q`.
Resultado em 29/11/2026: **232 aprovados**, sem exclusões.

| Arquivo | Cobertura |
| --- | --- |
| test_logica.py | Pontos, chances, nomes, recorde e ranking existentes |
| test_introducao.py | História, leitura manual, clique por trecho, espera sem prazo, skip, reinício e desenho |
| test_audio_abertura.py | MP3 real, troca de faixa, fades, falhas, volume e mudo |
| test_tarefas.py | Banco de perguntas e comparação das respostas |
| test_missoes.py | Digitação, cancelamento, respostas, rodadas e derrota |
| test_spawn_boss.py | Criação, posição válida e integração nos cinco mapas |
| test_encontros_boss.py | Q04-Q07: espera, F, prazo, penalidade e transições |
| test_entrega_quinta_sexta.py | Caminho, colisão, oclusão, pausa real, recursos, áudio, susto e guia |

Os testes usam eventos/superfícies reais do Pygame, drivers SDL dummy e dados
persistentes em diretórios temporários. Os testes de áudio combinam um mixer
simulado para observar chamadas com carregamento de WAVs no mixer real dummy.
Não verificam audição, teclado/mouse físicos ou desempenho na máquina final.
Critérios, diagnóstico inicial e etapas: `docs/aceite_quinta_sexta.md`.

Aceite da abertura: `docs/ABERTURA_REQUISITOS.md`. A main inicial desta etapa
tinha 182 aprovações e quatro expectativas antigas; testes passaram a usar
o intervalo atual de 20 s e aceitar o banco expandido com 19 questões.

Leitura manual: `docs/LEITURA_MANUAL.md`. Esperas de dez minutos simulados
não adiantam textos; a barra de progresso acompanha apenas os comandos.
