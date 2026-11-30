// Cloudflare Pages Function: /api/aprovacoes
//
// GET  ?projeto=Elma%20Maria[&atividade=Moodboard]  -> histórico do projeto (ou da atividade)
// GET  (sem projeto)                                  -> tudo, só para admin
// POST {projeto, atividade, decisao: "aprovado"|"ajustes", comentario?, autor?} -> grava
//
// Bindings: D1 "DB" (banco duarq-portal). Variáveis: REQUIRE_ACCESS="1", ADMIN_EMAILS="a@x.com,b@y.com".
// Quem pode o quê:
//   - o e-mail vem do Cloudflare Access (header Cf-Access-Authenticated-User-Email)
//   - admin vê e grava em qualquer projeto
//   - cliente só vê e grava nos projetos ligados ao e-mail dele na tabela `acessos`

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });

const limpa = (v, max) => (typeof v === "string" ? v.trim().slice(0, max) : "");

async function quem(request, env) {
  if (!env.DB) return { erro: json({ erro: "banco não configurado (binding DB)" }, 500) };
  const email = (request.headers.get("Cf-Access-Authenticated-User-Email") || "").toLowerCase();
  if (env.REQUIRE_ACCESS === "1" && !email) return { erro: json({ erro: "acesso não autorizado" }, 401) };
  const admins = (env.ADMIN_EMAILS || "").toLowerCase().split(",").map((s) => s.trim()).filter(Boolean);
  const admin = !email ? env.REQUIRE_ACCESS !== "1" : admins.includes(email);
  let projetos = [];
  if (email && !admin) {
    const { results } = await env.DB.prepare("SELECT projeto FROM acessos WHERE lower(email) = ?1").bind(email).all();
    projetos = results.map((r) => r.projeto);
  }
  return { email, admin, projetos };
}

const pode = (u, projeto) => u.admin || u.projetos.includes(projeto);

export async function onRequestGet({ request, env }) {
  const u = await quem(request, env);
  if (u.erro) return u.erro;
  const url = new URL(request.url);
  const projeto = limpa(url.searchParams.get("projeto"), 200);
  const atividade = limpa(url.searchParams.get("atividade"), 300);
  if (!projeto) {
    if (!u.admin) return json({ erro: "informe ?projeto=" }, 400);
    const { results } = await env.DB.prepare(
      "SELECT projeto, atividade, decisao, comentario, autor, criado_em FROM aprovacoes ORDER BY id DESC LIMIT 1000"
    ).all();
    return json({ admin: true, registros: results });
  }
  if (!pode(u, projeto)) return json({ erro: "sem acesso a este projeto" }, 403);
  const stmt = atividade
    ? env.DB.prepare(
        "SELECT atividade, decisao, comentario, autor, criado_em FROM aprovacoes WHERE projeto = ?1 AND atividade = ?2 ORDER BY id DESC LIMIT 100"
      ).bind(projeto, atividade)
    : env.DB.prepare(
        "SELECT atividade, decisao, comentario, autor, criado_em FROM aprovacoes WHERE projeto = ?1 ORDER BY id DESC LIMIT 500"
      ).bind(projeto);
  const { results } = await stmt.all();
  return json({ projeto, atividade: atividade || null, registros: results });
}

export async function onRequestPost({ request, env }) {
  const u = await quem(request, env);
  if (u.erro) return u.erro;
  let body;
  try { body = await request.json(); } catch { return json({ erro: "JSON inválido" }, 400); }
  const projeto = limpa(body.projeto, 200);
  const atividade = limpa(body.atividade, 300);
  const decisao = limpa(body.decisao, 20);
  const comentario = limpa(body.comentario, 2000);
  const autor = u.email || limpa(body.autor, 120) || "anônimo";
  if (!projeto || !atividade) return json({ erro: "projeto e atividade são obrigatórios" }, 400);
  if (!["aprovado", "ajustes"].includes(decisao)) return json({ erro: "decisao deve ser 'aprovado' ou 'ajustes'" }, 400);
  if (!pode(u, projeto)) return json({ erro: "sem acesso a este projeto" }, 403);
  await env.DB.prepare(
    "INSERT INTO aprovacoes (projeto, atividade, decisao, comentario, autor) VALUES (?1, ?2, ?3, ?4, ?5)"
  ).bind(projeto, atividade, decisao, comentario, autor).run();
  return json({ ok: true }, 201);
}
