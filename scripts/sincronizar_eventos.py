#!/usr/bin/env python3
"""Lê os eventos de ingressos.bardamassa.com.br e grava eventos.json para o site.

Roda sozinho pelo GitHub Actions (.github/workflows/sincronizar-eventos.yml).
Para esconder um evento do site, coloque o número dele (o que vem depois de "__"
no link) em eventos-ocultos.txt.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request

BASE = "https://ingressos.bardamassa.com.br"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "eventos.json")
OCULTOS = os.path.join(RAIZ, "eventos-ocultos.txt")
BRT = dt.timezone(dt.timedelta(hours=-3))
MESES = {"jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6,
         "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12}
UA = "Mozilla/5.0 (compatible; BarDaMassaSite/1.0; +https://bardamassa.com.br)"


def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def ocultos():
    ids = set()
    if os.path.exists(OCULTOS):
        for linha in open(OCULTOS, encoding="utf-8"):
            m = re.match(r"\s*(\d+)", linha)
            if m:
                ids.add(m.group(1))
    return ids


def limpar(texto):
    texto = html.unescape(texto or "")
    texto = re.sub(r"<[^>]+>", " ", texto)
    texto = texto.replace(" ", " ")
    return texto


def resumo(descricao, limite=170):
    linhas = [l.strip(" •\t") for l in limpar(descricao).splitlines()]
    linhas = [l for l in linhas if len(l) > 3]
    texto = " ".join(linhas[:2])
    texto = re.sub(r"\s+", " ", texto).strip()
    if len(texto) > limite:
        texto = texto[:limite].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
    return texto


def datas_do_cabecalho(pagina):
    """Pega início e fim do texto '12 dez - 2026 • 12h > 12 dez - 2026 • 18h'."""
    texto = limpar(pagina)
    achados = re.findall(r"(\d{1,2}) (jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez) - (\d{4}) • (\d{1,2})(?::(\d{2}))?h", texto)
    res = []
    for d, mes, ano, h, mi in achados[:2]:
        res.append(dt.datetime(int(ano), MESES[mes], int(d), int(h), int(mi or 0), tzinfo=BRT))
    return res


def ler_evento(url):
    pagina = baixar(url)
    ld = None
    for bloco in re.findall(r'<script type="application/ld\+json">(.*?)</script>', pagina, re.S):
        try:
            dado = json.loads(bloco)
        except ValueError:
            continue
        if isinstance(dado, dict) and dado.get("@type") == "Event":
            ld = dado
            break
    if not ld:
        raise ValueError("sem dados do evento em " + url)
    cab = datas_do_cabecalho(pagina)
    inicio = dt.datetime.fromisoformat(ld["startDate"]) if ld.get("startDate") else (cab[0] if cab else None)
    fim = cab[1] if len(cab) > 1 else None
    imagem = ld.get("image")
    if isinstance(imagem, list):
        imagem = imagem[0] if imagem else None
    return {
        "id": re.search(r"__(\d+)", url).group(1),
        "url": url,
        "titulo": limpar(ld.get("name", "")).strip(),
        "inicio": inicio.isoformat() if inicio else None,
        "fim": fim.isoformat() if fim else None,
        "imagem": imagem,
        "resumo": resumo(ld.get("description", "")),
        "vendas": "em breve" if re.search(r"VENDAS EM BREVE", pagina, re.I) else "abertas",
    }


def main():
    lista = baixar(BASE + "/")
    links = []
    for u in re.findall(r'href="(https://ingressos\.bardamassa\.com\.br/[a-z0-9-]+__\d+)"', lista):
        if u not in links:
            links.append(u)
    esconder = ocultos()
    agora = dt.datetime.now(BRT)
    eventos = []
    for u in links:
        ev_id = re.search(r"__(\d+)", u).group(1)
        if ev_id in esconder:
            print("oculto:", u)
            continue
        try:
            ev = ler_evento(u)
        except Exception as erro:  # um evento com problema não derruba os outros
            print("erro em", u, erro, file=sys.stderr)
            continue
        fim = ev["fim"] or ev["inicio"]
        if fim and dt.datetime.fromisoformat(fim) < agora:
            continue
        eventos.append(ev)
    eventos.sort(key=lambda e: e["inicio"] or "9999")

    antes = None
    if os.path.exists(SAIDA):
        try:
            antes = json.load(open(SAIDA, encoding="utf-8")).get("eventos")
        except ValueError:
            antes = None
    if not links:
        print("nenhum evento encontrado na página; mantendo o arquivo atual", file=sys.stderr)
        return
    if antes == eventos:
        print("sem mudanças")
        return
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump({"atualizado": agora.isoformat(timespec="minutes"), "fonte": BASE, "eventos": eventos},
                  f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("eventos.json atualizado:", len(eventos), "eventos")


if __name__ == "__main__":
    main()
