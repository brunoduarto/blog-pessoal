// Áreas privadas: /04-projetos, /09-databases, /portal (regras em lib/duarq-auth.js).
// O resto do site passa direto.
import { protege } from "../lib/duarq-auth.js";

const PRIVADAS = ["/04-projetos", "/09-databases", "/portal"];

export async function onRequest(ctx) {
  const p = new URL(ctx.request.url).pathname;
  if (PRIVADAS.some((a) => p === a || p.startsWith(a + "/") || p.startsWith(a + "."))) return protege(ctx);
  return ctx.next();
}
