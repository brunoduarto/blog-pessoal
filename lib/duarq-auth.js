// Controle de acesso das áreas privadas do du.art.br (Cloudflare Pages Functions).
//
// O Cloudflare Access faz o login (código por e-mail) e manda o e-mail no header
// Cf-Access-Authenticated-User-Email. Aqui decidimos o que cada e-mail pode ver:
//   - admin (ADMIN_EMAILS): tudo
//   - cliente: só o que é do(s) projeto(s) ligado(s) ao e-mail na tabela D1 `acessos`
//       /portal/portal-<projeto>
//       /04-projetos/.../<projeto>/...        (atividades, lista)
//       /04-projetos/atas/ata-n---<projeto>   (atas com o nome do projeto no título)
//   - o resto de /04-projetos e /09-databases é só do escritório

/** "Rodrigo Mendonça" -> "rodrigo-mendonca" (igual ao slug do Quartz, sem acentos). */
export const slug = (s) =>
  String(s || "")
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase()
    .trim()
    .replace(/\s+/g, "-");

export async function usuario(request, env) {
  const email = (request.headers.get("Cf-Access-Authenticated-User-Email") || "").toLowerCase();
  const admins = (env.ADMIN_EMAILS || "").toLowerCase().split(",").map((s) => s.trim()).filter(Boolean);
  if (!email) return { email: "", admin: env.REQUIRE_ACCESS !== "1", projetos: [] };
  if (admins.includes(email)) return { email, admin: true, projetos: [] };
  let projetos = [];
  if (env.DB) {
    const { results } = await env.DB.prepare("SELECT projeto FROM acessos WHERE lower(email) = ?1").bind(email).all();
    projetos = results.map((r) => r.projeto);
  }
  return { email, admin: false, projetos };
}

/** O cliente pode abrir este caminho? */
export function podeVer(pathname, projetos) {
  let p;
  try {
    p = decodeURIComponent(pathname);
  } catch {
    return false;
  }
  const segs = p.split("/").filter(Boolean).map(slug);
  const meus = projetos.map(slug).filter(Boolean);
  if (!segs.length || !meus.length) return false;
  const area = segs[0];
  if (area === "portal") return segs.length >= 2 && meus.some((m) => segs[1] === `portal-${m}`);
  if (area === "04-projetos")
    return meus.some((m) => segs.slice(1).some((s) => s === m || s.endsWith(`---${m}`)));
  return false; // 09-databases e qualquer outra área privada
}

const pagina = (status, titulo, texto, link) =>
  new Response(
    `<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">` +
      `<title>${titulo} · du.art.br</title><body style="font-family:system-ui,sans-serif;max-width:34rem;margin:15vh auto;padding:0 1.5rem;color:#333">` +
      `<h1 style="font-weight:500">${titulo}</h1><p>${texto}</p>${link ? `<p><a href="${link}">ir para o seu portal</a></p>` : ""}` +
      `<p style="color:#888;font-size:.85rem">estúdio duarq</p></body></html>`,
    { status, headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } }
  );

/** Middleware usado em functions/<área>/_middleware.js */
export async function protege({ request, env, next }) {
  const u = await usuario(request, env);
  if (u.admin) return next();
  if (!u.email) return pagina(401, "acesso restrito", "Esta área exige login.");
  if (podeVer(new URL(request.url).pathname, u.projetos)) {
    const r = await next();
    const h = new Headers(r.headers);
    h.set("cache-control", "private, no-store");
    return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
  }
  const portal = u.projetos.length ? `/portal/portal-${slug(u.projetos[0])}` : "";
  return pagina(403, "sem acesso", `O e-mail ${u.email} não tem acesso a esta página.`, portal);
}
