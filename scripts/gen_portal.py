"""Gera a seção de aprovações da página de portal de um cliente.
Uso: gen_portal.py <pasta projetos publicada> <nome do projeto> <arquivo do portal> [dominio]"""
import os, re, sys, yaml, urllib.parse
root, projeto, portal = sys.argv[1:4]
dominio = sys.argv[4] if len(sys.argv) > 4 else "https://du.art.br"
FASES = ["Estudos preliminares","Bases e rascunhos","Desenvolvimento de projeto","Documentos de construção","Acompanhamento de obra"]
SIT = {"done": "✔ feita", "in-progress": "◐ em andamento"}
linhas = []
pasta = os.path.join(root, "tarefas", projeto)
for f in sorted(os.listdir(pasta)):
    t = open(os.path.join(pasta, f), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S); meta = yaml.safe_load(m.group(1)) if m else {}
    if meta.get("publico") is not True: continue
    nome = f[:-3]
    fases = [x for x in (meta.get("fase") or [])]
    ordem = min([FASES.index(x) for x in fases if x in FASES] or [9])
    url = f"{dominio}/static/aprovar?" + urllib.parse.urlencode({"projeto": projeto, "atividade": nome}, quote_via=urllib.parse.quote)
    linhas.append((ordem, nome, ", ".join(fases) or "—", SIT.get(meta.get("status"), "○ aberta"), url))
linhas.sort()
tab = ["| etapa | fase | situação | |", "|---|---|---|---|"] + [f"| {n} | {fa} | {s} | [aprovar / comentar]({u}) |" for _, n, fa, s, u in linhas]
bloco = "<!-- aprovacoes:inicio -->\n## aprovar ou comentar\n" + "\n".join(tab) + "\n<!-- aprovacoes:fim -->"
t = open(portal, encoding="utf-8").read()
if "<!-- aprovacoes:inicio -->" in t:
    t = re.sub(r"<!-- aprovacoes:inicio -->.*?<!-- aprovacoes:fim -->", lambda _: bloco, t, flags=re.S)
else:
    t = t.rstrip() + "\n\n" + bloco + "\n"
open(portal, "w", encoding="utf-8").write(t)
print(len(linhas), "etapas")
