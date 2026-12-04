# Site oficial do Bar da Massa

Site publicado em **https://bardamassa.com.br** pelo GitHub Pages, a partir da branch `main` deste repositório.

## Como funciona

- O site inteiro é **um único arquivo**: `index.html`. HTML, estilos, scripts, logo oficial e escudo estão todos dentro dele.
- `CNAME` diz ao GitHub Pages que o domínio é `bardamassa.com.br`. Não apagar.
- `foto-*.jpg` são as fotos da casa usadas no site (vindas do banco de imagens do Drive, reduzidas para cerca de 200 KB cada). Para trocar uma foto, suba outra com o mesmo nome.
- `og.png` é a imagem de prévia quando o link é compartilhado (WhatsApp, Instagram). 1200 x 630 px.
- `.nojekyll` desliga o processamento do GitHub. Não apagar.
- O DNS do domínio fica na Cloudflare: 4 registros A no `@` (185.199.108.153, .109.153, .110.153, .111.153) e CNAME `www` para `diretoriabdm.github.io`, todos em **Somente DNS** (nuvem cinza). O subdomínio `ingressos` é da Ticketwork e não deve ser alterado.

## Como atualizar

1. Editar o `index.html`.
2. Testar abrindo o arquivo no navegador (a agenda usa o relógio de Brasília; dá para simular outra data mudando o relógio do teste).
3. `git commit` e `git push` na `main`. O GitHub Pages publica em cerca de 1 minuto.

## Onde fica cada coisa no `index.html` (dentro do `<script>` no fim do arquivo)

| O que mudar | Onde |
|---|---|
| Jogos do Galo (data, horário, adversário, canal, link do ingresso, abertura de vendas, avisos) | array `GALO`. Campos: `link` (Ticketwork), `saleFrom` ('AAAA-MM-DD HH:MM', antes disso aparece "Reservas em breve"), `saleLabel`, `note`, `music:false` (sem atração), `musicText` |
| Outras transmissões e eventos especiais | array `SPORTS`. Campos: `d`, `t`, `dur` (minutos), `label`, `title`, `comp`, `tv`, `tag` (Futebol, NBA, NFL, Tênis, F1, UFC...). Evento com reserva própria: `link`, `cta`, `note`, `pill` |
| Música fixa da semana | `MUSIC` (por dia da semana) |
| Segunda de EAFC27 (fixa, toda segunda à noite) | função `collect`, linha com `w === 1` |
| Card de entressafra do Galo ("O Galo volta em 2027") | aparece sozinho quando `GALO` não tem jogo futuro; função `renderBig` |
| Música de uma data específica | `MUSIC_DATES` (sobrepõe a regra fixa) e `SAMBA_AT` (horário do samba na feijoada) |
| Happy hour | `HAPPY` (regra) e `HAPPY_EXTRA` (datas especiais) |
| Feriados | `HOLIDAYS` |
| Horários de funcionamento | `CLOSE` e `CLOSE_MINS` |
| Título, descrição para o Google e prévia de link | `<head>` (title, meta description, og:*) e o bloco JSON-LD |

## Regras do site

- Plataforma **comercial**: toda frase deve dar vontade de conhecer a casa. Nada de tom de aviso ou administrativo.
- Antes de publicar, conferir na Ticketwork e na programação da semana se jogos, links e horários estão certos. Nunca inventar horário ou canal: se não houver confirmação, escrever "a confirmar".
- Só entra na agenda o que tiver pelo menos 75% da duração dentro do horário de funcionamento.
- Jogos do Galo primeiro. Nome do jogo com o mandante primeiro ("Bahia x Galo").
- Em dia de jogo do Galo, a partir de 4h antes do jogo os botões levam ao ingresso do jogo (a Tagme bloqueia esses dias).
- Visual: nunca azul nem vermelho. Logo oficial sempre a partir dos arquivos oficiais, nunca recriada com fonte. Área externa é "Esplanada". Escrever "Chopp Brahma".
- Mesma informação igual em todo o site, no evento da Ticketwork e no Instagram.
- Sem travessões nos textos.

## Eventos da casa (automático)

- Os eventos de **ingressos.bardamassa.com.br** aparecem sozinhos no topo de "Próximos eventos".
- Um robô do GitHub (Actions › "Sincronizar eventos da Ticketwork") lê a Ticketwork **de hora em hora** e grava `eventos.json`. O site lê esse arquivo.
- Para rodar na hora: aba **Actions** › "Sincronizar eventos da Ticketwork" › **Run workflow**.
- Para **esconder** um evento do site (ex.: evento só para medir demanda): coloque o número dele (o que vem depois de `__` no link) em `eventos-ocultos.txt`.
- Texto próprio para um evento: objeto `TW_TEXTO` no `index.html` (pelo número do evento). Sem isso, o site usa o início da descrição da Ticketwork.
- O script fica em `scripts/sincronizar_eventos.py`.

## Escudos dos clubes

- Os cards mostram os escudos quando o título é "Time A x Time B" e os dois times estão no objeto `LOGOS` do `index.html` (arquivos oficiais servidos pela ESPN). O escudo do Galo é o arquivo oficial do site.
- Time novo: acrescentar no `LOGOS` com o código da ESPN.
