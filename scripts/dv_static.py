"""Substitui blocos dataviewjs por HTML estático (o que o Quartz Syncer faria no sync)."""
import os, re, sys, yaml, html
root = sys.argv[1]
FASES = ["Estudos preliminares","Bases e rascunhos","Desenvolvimento de projeto","Documentos de construção","Acompanhamento de obra"]
CURTO = ["estudos","bases","desenvolv.","documentos","obra"]
def fm(path):
    t = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    return (yaml.safe_load(m.group(1)) or {}) if m else {}, t
def linkname(v):
    return re.sub(r"^\[\[|\]\]$", "", str(v)).split("|")[0]
ativ = []
for d, _, fs in os.walk(os.path.join(root, "tarefas")):
    for f in fs:
        meta, _ = fm(os.path.join(d, f))
        if "atividade" in (meta.get("tags") or []):
            ativ.append(meta)
def bar(ok, tot, mini=False):
    pct = round(100*ok/tot) if tot else 0
    lab = f"{pct}%" if mini else f"{ok}/{tot} · {pct}%"
    return f'<div class="duarq-prog{" duarq-prog-mini" if mini else ""}"><div class="duarq-prog-fill" style="width:{pct}%"></div><span>{lab}</span></div>'
def proj_html(nome):
    a = [x for x in ativ if any(linkname(p) == nome for p in x.get("projects") or [])]
    if not a: return "<p>nenhuma atividade ligada a este projeto ainda.</p>"
    feitas = sum(x.get("status") == "done" for x in a)
    rows = ""
    for f in FASES:
        g = [x for x in a if f in (x.get("fase") or [])]
        ok = sum(x.get("status") == "done" for x in g); andam = sum(x.get("status") == "in-progress" for x in g)
        rows += f"<tr><td>{f}</td><td>{bar(ok,len(g))}</td><td>{str(andam)+' em andamento' if andam else ''}</td></tr>"
    return f'<div class="duarq-prog-total"><b>progresso geral</b>{bar(feitas,len(a))}</div><table class="duarq-prog-tabela">{rows}</table>'
def matriz_html():
    projs = []
    pd = os.path.join(root, "lista de projetos")
    for f in os.listdir(pd):
        meta, _ = fm(os.path.join(pd, f))
        if meta.get("tipo_nota") == "projeto": projs.append((str(meta.get("numero","")), f[:-3], meta.get("status","")))
    projs.sort()
    lines = ["| projeto | status | geral | " + " | ".join(CURTO) + " |", "|" + "---|" * (3 + len(CURTO))]
    for _, nome, st in projs:
        a = [x for x in ativ if any(linkname(p) == nome for p in x.get("projects") or [])]
        cells = [f"[[{nome}]]", str(st), bar(sum(x.get('status')=='done' for x in a), len(a), True)]
        for f in FASES:
            g = [x for x in a if f in (x.get("fase") or [])]
            cells.append(bar(sum(x.get('status')=='done' for x in g), len(g), True))
        lines.append("| " + " | ".join(cells) + " |")
    return '<div class="duarq-matriz">\n\n' + "\n".join(lines) + "\n\n</div>"

BLOCK = re.compile(r"```dataviewjs\n.*?```", re.S)
n = 0
for d, _, fs in os.walk(root):
    for f in fs:
        if not f.endswith(".md"): continue
        p = os.path.join(d, f); t = open(p, encoding="utf-8").read()
        if "```dataviewjs" not in t: continue
        rep = matriz_html() if f == "atividades.md" else proj_html(f[:-3])
        t = BLOCK.sub(lambda m: "\n" + rep + "\n\n*valores do último sync*\n", t)
        open(p, "w", encoding="utf-8").write(t); n += 1
print("converted", n, "notes;", len(ativ), "atividades")
