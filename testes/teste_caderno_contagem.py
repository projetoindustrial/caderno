#!/usr/bin/env python3
"""Confere se todos os textos que dizem "N módulos" do Caderno batem com os módulos reais.
Uso (na raiz do repositório caderno):  python3 testes/teste_caderno_contagem.py
Saída 0 = consistente; 1 = divergência (ex.: módulo novo sem atualizar os textos)."""
import re, json, pathlib, sys
raiz = pathlib.Path(".")
idx = (raiz / "index.html").read_text(encoding="utf-8")
reais = len(set(re.findall(r'<section class="module" data-module="([^"]+)"', idx)))
abas = len(set(re.findall(r'class="tab[^"]*" data-target="([^"]+)"', idx)))
erros = []
if reais != abas:
    erros.append(f"módulos no HTML ({reais}) != abas ({abas})")
textos = {"index.html": idx, "llms.txt": (raiz / "llms.txt").read_text(encoding="utf-8"),
          "README.md": (raiz / "README.md").read_text(encoding="utf-8"),
          "manifest.json": (raiz / "manifest.json").read_text(encoding="utf-8")}
achados = []
for nome, t in textos.items():
    for n in re.findall(r"(\d+)\s+módulos", t):
        achados.append((nome, int(n)))
    for n in re.findall(r"Módulos \((\d+)\)", t):
        achados.append((nome + " (cabeçalho da lista)", int(n)))
for nome, n in achados:
    if n != reais:
        erros.append(f"{nome}: diz {n}, existem {reais}")
llms = textos["llms.txt"]
sec = llms.split("## Módulos", 1)[1].split("\n## ", 1)[0] if "## Módulos" in llms else ""
itens = len(re.findall(r"^- ", sec, re.M))
if itens != reais:
    erros.append(f"llms.txt lista {itens} módulos, existem {reais}")
print(f"módulos reais: {reais}; abas: {abas}; menções conferidas: {len(achados)}; itens em llms.txt: {itens}")
for e in erros:
    print("ERRO:", e)
sys.exit(1 if erros else 0)
