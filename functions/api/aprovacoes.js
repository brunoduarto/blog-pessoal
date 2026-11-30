// Cloudflare Pages Function: /api/aprovacoes
// GET  ?projeto=Elma%20Maria[&atividade=Moodboard]  -> histórico
// POST {projeto, atividade, decisao: "aprovado"|"ajustes", comentario?, autor?} -> grava
// Binding necessário: D1 "DB" (banco duarq-portal).
// Com Cloudflare Access na frente de /api/*, o e-mail do usuário vem no header
// Cf-Access-Authenticated-User-Email e é usado como autor.
// Defina REQUIRE_ACCESS = "1" nas variáveis do projeto para recusar chamadas sem Access.

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });

const limpa = (v, max) => (typeof v === "string" ? v.trim().slice(0, max) : "");

function usuario(request, env) {
  if (!env.DB) return { erro: json({ erro: "banco não configurado (binding DB)" }, 500) };
  const email = request.headers.get("Cf-Access-Authenticated-User-Email");
  if (env.REQUIRE_ACCESS === "1" && !email) return { erro: json({ erro: "acesso não autorizado" }, 401) };
  return { email };
}

export async function onRequestGet({ request, env }) {
  const u = usuario(request, env);
  if (u.erro) return u.erro;
  const url = new URL(request.url);
  const projeto = limpa(url.searchParams.get("projeto"), 200);
  const atividade = limpa(url.searchParams.get("atividade"), 300);
  if (!projeto) return json({ erro: "informe ?projeto=" }, 400);
  const sql = atividade
    ? "SELECT atividade, decisao, comentario, autor, criado_em FROM aprovacoes WHERE projeto = ?1 AND atividade = ?2 ORDER BY id DESC LIMIT 100"
    : "SELECT atividade, decisao, comentario, autor, criado_em FROM aprovacoes WHERE projeto = ?1 ORDER BY id DESC LIMIT 500";
  const stmt = atividade ? env.DB.prepare(sql).bind(projeto, atividade) : env.DB.prepare(sql).bind(projeto);
  const { results } = await stmt.all();
  return json({ projeto, atividade: atividade || null, registros: results });
}

export async function onRequestPost({ request, env }) {
  const u = usuario(request, env);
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
  await env.DB.prepare(
    "INSERT INTO aprovacoes (projeto, atividade, decisao, comentario, autor) VALUES (?1, ?2, ?3, ?4, ?5)"
  ).bind(projeto, atividade, decisao, comentario, autor).run();
  return json({ ok: true }, 201);
}
