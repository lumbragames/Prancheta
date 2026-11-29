# Como fazer e postar um short do Prancheta (instruções para a tarefa agendada)

1. Clonar este branch: `git clone --depth 1 -b shorts https://github.com/lumbragames/prancheta shorts`
   e o site/APK: `git clone --depth 1 https://github.com/lumbragames/prancheta site` (precisa de add_repo lumbragames/prancheta com push).
2. Extrair o jogo do APK: `mkdir apkx && cd apkx && unzip -q ../site/prancheta.apk 'assets/*'` e servir: `cd assets && python3 -m http.server 8765 &`.
3. Capturar telas reais (1920x1080) com Playwright + /usr/bin/google-chrome: `python3 tools/capture.py shots "<Clube>"`
   (gera título, modos, clubes, início da carreira e abas ELENCO/TÁTICA/BASE/JOGOS/MERCADO/CLUBE/CARREIRA/NEGÓCIOS/MUNDO).
   Para telas diferentes use `tools/explore.py '["Pular","Agora não","COMEÇAR", ...]'` (clica por texto, salva shots/x.png).
   Varie o clube (ex.: Série D, clubes de outros países) e as abas/sub-abas a cada vídeo.
4. Escrever o roteiro JSON (ver `roteiros/`): 5–7 cenas, total entre 30 e 60 s (cena ~5–6 s + final 4–5 s).
   Gancho forte nos primeiros 3 s. Só afirmar o que o jogo realmente tem (confira nas telas). Sem números inventados.
4b. NARRAÇÃO COM VOZ DE IA (obrigatória — vídeo sem voz fica ruim): cada cena tem o campo "say" (1–2 frases curtas, faladas,
   naturais, empolgadas, em português do Brasil) e o "end" também tem "say" (chamada: "baixa grátis pelo link na bio").
   Rode `python3 tools/narrar.py roteiros/<id>.json <id>` dentro deste clone: ele faz push dos textos e o GitHub Actions
   (workflow .github/workflows/narracao.yml, voz pt-BR-AntonioNeural, grátis) gera os MP3 em narracao/. Depois coloque
   "voice_dir": "narracao/<id>" no roteiro. O render ajusta a duração de cada cena à fala e abaixa a música sob a voz.
   Mantenha o total entre 30 e 60 s (falas curtas). Exemplo completo: roteiros/002-voz.json.
   VOZ: use SEMPRE "voz": "en-US-BrianMultilingualNeural" e "vel": "+0%" no roteiro (voz escolhida pelo dono; ela fala português com os textos em português).
   PRONÚNCIA: nos textos "say", NUNCA escreva "SAF" — escreva sempre "Sáfe" (senão a voz soletra S-A-F). Na tela pode continuar "SAF".
   ROTEIRO MENOS ROBÓTICO (pedido do dono): nada de frase de propaganda/lista de recursos. Fale como um jogador contando
   o que fez, em primeira pessoa, com gíria leve e reação: "Olha o que aconteceu...", "peguei o Remo na Série D...",
   "e aí que vem a melhor parte". Conte UMA história/um momento por vídeo, com começo, virada e final; frases curtas,
   com pausas ("..."), sem repetir o nome do jogo em toda cena. Gancho curioso no 1º segundo. Final convidando de forma natural
   ("se quiser testar, é grátis, link na bio").
5. Música original: `python3 tools/music.py music.wav <duração+1> <seed>`; render: `python3 tools/render.py roteiro.json videos/<nome>.mp4`.
   Conferir frames com ffmpeg antes de postar. Duração 30–60 s obrigatória.
6. Commit do vídeo + roteiro + histórico neste branch e push. URL pública:
   `https://raw.githubusercontent.com/lumbragames/Prancheta/shorts/videos/<nome>.mp4`
7. Cloudinary `upload-asset` (resource_type video, asset_folder prancheta-shorts) com essa URL → usar o `secure_url`.
8. Windsor: YouTube `upload_video` (conta 134647, public, made_for_kids false, category 20), Instagram `create_video_post`
   (conta 17841466728286369, Reels), TikTok `create_video_post` (conta _000c57zabiqfmDSbrizqmoX6a4Te8KMsKA2).
   Se der rate limit, esperar 1–2 min e tentar de novo (até 3 vezes). Se uma rede falhar, postar nas outras e registrar.
9. Atualizar `historico.md` (data, tema, ids/erros) para nunca repetir tema seguido.

10. FILA DE PENDENTES: antes de fazer o vídeo novo, leia historico.md. Todo vídeo cujo post FALHOU no YouTube ou no TikTok
    (e que o dono não marcou como postado à mão) deve ser tentado de novo nessas redes, com o mesmo secure_url do Cloudinary,
    só do dia atual ou do anterior. Marque no histórico o resultado. Exceção: 2026-11-29 manhã (base e joias) — o dono já postou à mão
    no TikTok, não repostar lá.
11. TikTok: se der "URL must be on a domain ... verified for Windsor's TikTok app", tente UMA vez com a URL do Cloudinary e uma
    com a raw.githubusercontent; se as duas falharem, registre e siga (chamado aberto no Windsor, ref. 59589084).
    YouTube: "rate-limited" — até 3 tentativas com 2 min de intervalo; se falhar, fica na fila para a próxima tarefa.
