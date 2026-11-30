# leia-me

vault recriado a partir do Notion "trabalho / Projetos arquitetônicos". Atualizado em 30/11/2026.

## como está organizado
| pasta / arquivo | o que é |
|---|---|
| `lista de projetos/` | uma nota por projeto (ficha, progresso, quadro, atas, follow-ups) |
| `tarefas/<projeto>/` | as 54 atividades padrão de cada projeto, **uma página cada** (TaskNotes, tags `#todo` `#atividade`) |
| `atas/` | atas de reunião, ligadas ao projeto pela propriedade `projeto` |
| [[projetos.base]] | lista de projetos (ativos, por status, potenciais, todos) |
| [[atividades.base]] | atividades: por fase, quadro, P1 abertas, com prazo — com views "deste projeto" |
| [[atas.base]] · [[tarefas.base]] | atas · tarefas avulsas (fora das 54 padrão) |
| [[atividades]] | matriz de progresso: projeto × fase |

## página de atividade
| propriedade | valores |
|---|---|
| status | open (aberta), in-progress (em andamento), done (feita) |
| priority | P1 🔥, P2, P3, P4, P5 (configuradas no TaskNotes) |
| fase | Estudos preliminares, Bases e rascunhos, Desenvolvimento de projeto, Documentos de construção, Acompanhamento de obra |
| tipo | Required, Documento, Mapa mental, Administração, Outsourcing, Desenho/Projeto |
| projects | link para o projeto |
| scheduled / due | início e prazo |
| publico | sim/não (visível ao cliente, como no Notion) |
| status_notion | o status original do Notion (só nos projetos convertidos) |

Na conversão: "Feito" marcado ou status "Completo" → **done**; "Em progresso" → **in-progress**; resto → **open**. Os estados são os dados de exemplo do template, iguais nos 3 projetos.

## novo projeto
crie uma nota em `lista de projetos`. O Templater pergunta nome, status, tipo e número, e cria as 54 páginas em `tarefas/<nome>/` (aviso no canto da tela quando terminar).

## plugins
- **Bases**, **Canvas**: nativos.
- **TaskNotes**: páginas de atividade e tarefas; prioridades P1–P5.
- **Dataview**: barras de progresso (Bases não calcula porcentagem entre notas).
- **Templater**: modelos de projeto e de ata.
- **Annotator**, **Claudian**, **Full Calendar Remastered** (adicionar a pasta `atas` e a fonte TaskNotes nas configurações dele).

## valores das propriedades do projeto e das atas
- status (projeto): Potential, Waitlist, On the boards, In construction, Complete
- tipo_de_projeto: arquitetônico, design, incêndio, renderização, detalhamento, móveis planejados, parametrização · categoria: Commercial, Residential
- tipo_reuniao: Client Review, Design Charrette, Construction (Weekly), Consultant Coordination, Post-mortem, Contractor
- fase (ata): Predesign, Schematic Design, Design Development, Construction Documents, Construction Observation
