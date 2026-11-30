# scripts de publicação do vault

- `dv_static.py <pasta>` — troca blocos `dataviewjs` por HTML estático (barras de progresso).
- `gen_portal.py <pasta projetos> "<Projeto>" <arquivo portal> [domínio]` — gera a tabela "aprovar ou comentar" do portal de um cliente, só com atividades `publico: true`.

# backend (Cloudflare Pages Functions)

- `functions/api/aprovacoes.js` — GET/POST de aprovações, grava no D1 `duarq-portal` (binding `DB`).
- `quartz/static/aprovar.html` — página de aprovação (`/static/aprovar?projeto=…&atividade=…`).
- `wrangler.toml.exemplo` — renomear para `wrangler.toml` e preencher `name` com o nome do projeto no Cloudflare Pages.
- Build command no Cloudflare Pages (v5): `npx quartz plugin install && npx quartz build`, output `public`.
