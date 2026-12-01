"""HTML do painel de progresso (portal do cliente e nota do projeto).

Espelha os blocos dataviewjs do vault (portal/*.md e 04 projetos/lista/*.md):
o Quartz Syncer roda o dataviewjs no Obsidian; publish_local.py usa estas funções
para gerar o mesmo HTML sem o Obsidian. Se mudar um, mude o outro.
"""
import html, json, os, urllib.parse

# ordem das atividades (a mesma do canvas "fluxo"; também usada nos botões << >> das páginas)
ORDEM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ordem_atividades.json"), encoding="utf-8"))

FASES = ["Estudos preliminares", "Bases e rascunhos", "Desenvolvimento de projeto",
         "Documentos de construção", "Acompanhamento de obra"]
DESC = {
    "Estudos preliminares": "levantamento, programa de necessidades e primeiras ideias.",
    "Bases e rascunhos": "implantação, volumetria e primeiras plantas.",
    "Desenvolvimento de projeto": "plantas, cortes, materiais e compatibilização.",
    "Documentos de construção": "pranchas executivas, detalhes e aprovações.",
    "Acompanhamento de obra": "visitas, ajustes e entrega.",
}
CHIP = {"done": ("feita", "dq-feita"), "in-progress": ("em andamento", "dq-andamento")}


def _pos(x):
    return ORDEM.index(x["_name"]) if x["_name"] in ORDEM else 999


def _slug(s):
    import re
    return re.sub(r"[?#]", "", re.sub(r"\s+", "-", s).replace("&", "-and-").replace("%", "-percent")).lower()


def _lnk(x):
    v = x["_path"]
    href = "/" + "/".join(_slug(p) for p in v.split("/"))
    return f'<a class="internal-link" data-href="{html.escape(v)}" href="{href}">{html.escape(x["_name"])}</a>'


def _st(s):
    return CHIP.get(s, ("aberta", "dq-aberta"))


def _pct(a, b):
    return round(100 * a / b) if b else 0


def _n(g, s):
    return sum(1 for x in g if x.get("status") == s)


def painel(ativ, ticker=False, rotulo="progresso do projeto"):
    if not ativ:
        return "<p>nenhuma atividade ligada a este projeto ainda.</p>"
    tot, feitas, andam = len(ativ), _n(ativ, "done"), _n(ativ, "in-progress")
    p = _pct(feitas, tot)
    cards = ""
    for i, f in enumerate(FASES):
        g = sorted([x for x in ativ if f in (x.get("fase") or [])], key=_pos)
        ok, an = _n(g, "done"), _n(g, "in-progress")
        q = _pct(ok, len(g))
        extra = f" · {an} em andamento" if an else ""
        itens = "".join(f'<li><i class="dq-dot {_st(x.get("status"))[1]}"></i>{_lnk(x)}<span>{_st(x.get("status"))[0]}</span></li>' for x in g)
        cards += (f'<details class="dq-card dq-f{i + 1}"><summary><div class="dq-label">fase 0{i + 1}</div><h3>{f}</h3>'
                  f'<p>{DESC[f]}</p><div class="dq-meter"><span>{ok}/{len(g)} etapas{extra}</span>'
                  f'<div class="dq-bar"><i style="width:{q}%"></i></div><b>{q}%</b></div></summary>'
                  f'<ul class="dq-etapas">{itens}</ul></details>')
    tk = ""
    if ticker:
        txt = " • ".join(["estúdio duarq"] + [f.lower() for f in FASES]) + " • "
        tk = f'<div class="dq-ticker"><div class="dq-ticker-track"><span>{txt * 3}</span><span>{txt * 3}</span></div></div>'
    return (f'<div class="dq-painel">{tk}<div class="dq-hero"><div class="dq-hero-txt">'
            f'<div class="dq-label">{rotulo}</div><div class="dq-big">{feitas} de {tot} etapas concluídas</div>'
            f'<div class="dq-legend"><span><i class="dq-dot dq-feita"></i><b>{feitas}</b> feitas</span>'
            f'<span><i class="dq-dot dq-andamento"></i><b>{andam}</b> em andamento</span>'
            f'<span><i class="dq-dot dq-aberta"></i><b>{tot - feitas - andam}</b> abertas</span></div></div>'
            f'<div class="dq-ring" style="background:conic-gradient(var(--secondary) 0 {p}%, var(--lightgray) {p}% 100%)">'
            f'<div><b>{p}%</b><small>progresso</small></div></div></div>'
            f'<div class="dq-cards">{cards}</div></div>')


def etapas(ativ, proj, dominio):
    a = [x for x in ativ if x.get("publico") is True]
    a.sort(key=_pos)
    L = ["| etapa | fase | situação | |", "|---|---|---|---|"]
    for x in a:
        nome = x["_name"]
        u = f"{dominio}/static/aprovar?" + urllib.parse.urlencode(
            {"projeto": proj, "atividade": nome}, quote_via=urllib.parse.quote)
        lab, cls = CHIP.get(x.get("status"), ("aberta", "dq-aberta"))
        L.append(f'| [[04 projetos/atividades/{proj}/{nome}\\|{nome}]] | {", ".join(x.get("fase") or []) or "sem fase"} | '
                 f'<span class="dq-chip {cls}">{lab}</span> | <a class="dq-btn" href="{u}">revisar</a> |')
    return "\n".join(L)
