"""Simula o Quartz Syncer: copia do vault para content/ as notas com publish: true,
os .base/.canvas que elas linkam, e troca dataviewjs por HTML estático."""
import os, re, sys, yaml, json, html, shutil, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duarq_html
VAULT, CONTENT = sys.argv[1], sys.argv[2]
FM = re.compile(r"^---\n(.*?)\n---\n", re.S)
FASES = ["Estudos preliminares","Bases e rascunhos","Desenvolvimento de projeto","Documentos de construção","Acompanhamento de obra"]
CURTO = ["estudos","bases","desenvolv.","documentos","obra"]
def meta(p):
    t = open(p, encoding="utf-8").read(); m = FM.match(t)
    return (yaml.safe_load(m.group(1)) or {}) if m else {}, t
allfiles = {}
for root, dirs, files in os.walk(VAULT):
    dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("_modelos", "_sistema")]
    for f in files:
        rel = os.path.relpath(os.path.join(root, f), VAULT).replace(os.sep, "/")
        allfiles[rel] = os.path.join(root, f)
byname = {}
for rel in allfiles: byname.setdefault(os.path.basename(rel), []).append(rel)
ativ = []
for rel, p in allfiles.items():
    if rel.startswith("04 projetos/atividades/") and rel.endswith(".md"):
        m, _ = meta(p); m["_name"] = os.path.basename(rel)[:-3]; m["_path"] = rel[:-3]; ativ.append(m)
def ln(v): return re.sub(r"^\[\[|\]\]$", "", str(v)).split("|")[0]
def of(proj): return [x for x in ativ if any(ln(p) == proj for p in x.get("projects") or [])]
def bar(ok, tot, mini=False):
    pct = round(100*ok/tot) if tot else 0
    return f'<div class="duarq-prog{" duarq-prog-mini" if mini else ""}"><div class="duarq-prog-fill" style="width:{pct}%"></div><span>{f"{pct}%" if mini else f"{ok}/{tot} · {pct}%"}</span></div>'
def progresso(proj):
    a = of(proj)
    if not a: return "<p>nenhuma atividade ligada a este projeto ainda.</p>"
    rows = ""
    for f in FASES:
        g = [x for x in a if f in (x.get("fase") or [])]; ok = sum(x.get("status")=="done" for x in g); an = sum(x.get("status")=="in-progress" for x in g)
        rows += f"<tr><td>{f}</td><td>{bar(ok,len(g))}</td><td>{str(an)+' em andamento' if an else ''}</td></tr>"
    return f'<div class="duarq-prog-total"><b>progresso geral</b>{bar(sum(x.get("status")=="done" for x in a),len(a))}</div><table class="duarq-prog-tabela">{rows}</table>'
def matriz():
    projs = []
    for rel, p in allfiles.items():
        if rel.startswith("04 projetos/lista/") and rel.endswith(".md"):
            m, _ = meta(p)
            if m.get("tipo_nota") == "projeto": projs.append((str(m.get("numero","")), os.path.basename(rel)[:-3], m.get("status","")))
    L = ["| projeto | status | geral | " + " | ".join(CURTO) + " |", "|" + "---|"*(3+len(CURTO))]
    for _, n, st in sorted(projs):
        a = of(n); c = [f"[[{n}]]", str(st), bar(sum(x.get('status')=='done' for x in a), len(a), True)]
        for f in FASES:
            g = [x for x in a if f in (x.get("fase") or [])]; c.append(bar(sum(x.get('status')=='done' for x in g), len(g), True))
        L.append("| " + " | ".join(c) + " |")
    return '<div class="duarq-matriz">\n\n' + "\n".join(L) + "\n\n</div>"
def portal(block):
    proj = re.search(r'const proj = "([^"]+)"', block).group(1); dom = re.search(r'const dominio = "([^"]+)"', block).group(1)
    sit = {"done": "✔ feita", "in-progress": "◐ em andamento"}
    a = [x for x in of(proj) if x.get("publico") is True]
    a.sort(key=lambda x: min([FASES.index(f) for f in (x.get("fase") or []) if f in FASES] or [9]))
    L = ["| etapa | fase | situação | |", "|---|---|---|---|"]
    for x in a:
        u = f"{dom}/static/aprovar?" + urllib.parse.urlencode({"projeto": proj, "atividade": x["_name"]}, quote_via=urllib.parse.quote)
        L.append(f"| [[{x['_name']}]] | {', '.join(x.get('fase') or [])} | {sit.get(x.get('status'), '○ aberta')} | [aprovar / comentar]({u}) |")
    return "\n".join(L)
BLOCK = re.compile(r"```dataviewjs\n(.*?)```", re.S)
LINK = re.compile(r"!?\[\[([^\]|#]+)")
pub, extra = [], set()
for rel, p in allfiles.items():
    if not rel.endswith(".md"): continue
    m, t = meta(p)
    if m.get("publish") is not True: continue
    name = os.path.basename(rel)[:-3]
    def rep(mm):
        b = mm.group(1)
        if "const proj" in b and "aprovar" in b:
            proj = re.search(r'const proj = "([^"]+)"', b).group(1); dom = re.search(r'const dominio = "([^"]+)"', b).group(1)
            return (duarq_html.painel(of(proj), True, "estúdio duarq · área do cliente") + "\n\n## etapas para acompanhar\n"
                    + duarq_html.etapas(of(proj), proj, dom) + "\n")
        if "projetos =" in b and "curto" in b: return matriz() + "\n\n*valores do último sync*\n"
        if "painel(" in b: return duarq_html.painel(of(name), False, "progresso do projeto") + "\n"
        return progresso(name) + "\n\n*valores do último sync*\n"
    t = BLOCK.sub(rep, t)
    for lk in LINK.findall(re.sub(r"```.*?```", "", t, flags=re.S)):
        lk = lk.strip()
        if lk.endswith((".base", ".canvas")):
            for hit in byname.get(os.path.basename(lk), []): extra.add(hit)
    pub.append((rel, t))
# arquivos de canvas linkados também puxam os .base que eles exibem
for rel in list(extra):
    if rel.endswith(".canvas"):
        for n in json.load(open(allfiles[rel]))["nodes"]:
            if n["type"] == "file" and n["file"].endswith(".base"): extra.add(n["file"])
for rel, t in pub:
    d = os.path.join(CONTENT, rel); os.makedirs(os.path.dirname(d), exist_ok=True); open(d, "w", encoding="utf-8").write(t)
for rel in sorted(extra):
    d = os.path.join(CONTENT, rel); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy(allfiles[rel], d)
print(len(pub), "notas;", len(extra), "bases/canvas:", sorted(extra))
