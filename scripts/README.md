# scripts de publicação do vault

O conteúdo de `content/` agora espelha o vault **duarq** (`D:\Google Drive\Vaults do Obsidian\duarq`): só notas com `publish: true`, nos mesmos caminhos. O caminho normal é publicar pelo plugin Quartz Syncer; `publish_local.py <vault> content` faz o mesmo localmente (inclui dataviewjs → HTML).


- `dv_static.py <pasta>` — troca blocos `dataviewjs` por HTML estático (barras de progresso).
- `gen_portal.py <pasta projetos> "<Projeto>" <arquivo portal> [domínio]` — gera a tabela "aprovar ou comentar" do portal de um cliente, só com atividades `publico: true`.

# backend (Cloudflare Pages Functions)

- `functions/api/aprovacoes.js` — GET/POST de aprovações, grava no D1 `duarq-portal` (binding `DB`).
- `quartz/static/aprovar.html` — página de aprovação (`/static/aprovar?projeto=…&atividade=…`).
- `wrangler.toml` — projeto `sitedu`: binding D1 `DB` e `REQUIRE_ACCESS=1` (produção e prévias).
- Build command no Cloudflare Pages (v5): `npx quartz plugin install && npx quartz build`, output `public`.
