# Sons

Pasta para efeitos sonoros e trilhas do jogo.

## Conteudo atual

- `chefe_susto.wav`: diz: "You're fired!". Vem do personagem "Benson", de apenas um show. É utilizado quando o chefe dá o "susto".
- `escritorio_loop.wav`: loop músical principal do jogo. Toca enquanto o jogador estiver jogando.

## Recomendações

- Use formatos leves, como `.ogg` para musica e `.wav` para efeitos curtos.
- Normalize volume para evitar diferencas bruscas entre arquivos.
- Documente a origem dos audios quando forem externos.

## Abertura narrativa

- `wakeup.mp3`: arquivo fornecido pelo usuário em 29/11/2026, copiado sem
  alteração de conteúdo. Duração de 104,568 s, estéreo, 44100 Hz, 2.509.693 bytes.
- SHA-256: `6e6eac4c2203ab052a3565cb3d8d729d98c0ff15503ca0f2bde9d4e02d58818d`.
- É carregado ao escolher Jogar e toca em loop durante a leitura, sem
  reiniciar a cada trecho ou cena. Não há duração fixa para a abertura.
  Ao concluir ou pular a leitura: fade-out
  de 600 ms, troca para `escritorio_loop.wav` e fade-in de 600 ms.
- Um único stream impede sobreposição; F10 e -/+ funcionam na abertura.
- Não é necessário ffmpeg, gerar sons ou instalar codecs externos para jogar
  no ambiente validado. A reprodução do MP3 foi verificada no Pygame/SDL.
