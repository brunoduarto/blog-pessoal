---
title: portal · Elma Maria
password: teste
unlisted: true
comments: false
---

> [!info] página de teste
> conteúdo cifrado no build (AES-256-GCM) e decifrado no navegador. A senha de teste é `teste`.

## andamento
![[lista de projetos/Elma Maria#progresso]]

## etapas visíveis ao cliente
```base
filters:
  and:
    - file.hasTag("atividade")
    - projects.contains(link("lista de projetos/Elma Maria"))
    - publico == true
views:
  - type: table
    name: etapas
    groupBy:
      property: status
      direction: ASC
    order:
      - file.name
      - fase
      - due
```

<!-- aprovacoes:inicio -->
## aprovar ou comentar
| etapa | fase | situação | |
|---|---|---|---|
| Contrato + Proposta | Estudos preliminares | ◐ em andamento | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Contrato%20%2B%20Proposta) |
| Moodboard | Estudos preliminares | ✔ feita | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Moodboard) |
| Programação | Estudos preliminares | ✔ feita | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Programa%C3%A7%C3%A3o) |
| Revisão de orçamento | Estudos preliminares, Bases e rascunhos, Desenvolvimento de projeto, Documentos de construção | ○ aberta | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Revis%C3%A3o%20de%20or%C3%A7amento) |
| Termo de abertura do projeto | Estudos preliminares | ✔ feita | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Termo%20de%20abertura%20do%20projeto) |
| Contratação empresa execução | Bases e rascunhos | ✔ feita | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Contrata%C3%A7%C3%A3o%20empresa%20execu%C3%A7%C3%A3o) |
| Coordenação estrutural + pacote arquitetônico p - engenheiro | Documentos de construção, Desenvolvimento de projeto | ○ aberta | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Coordena%C3%A7%C3%A3o%20estrutural%20%2B%20pacote%20arquitet%C3%B4nico%20p%20-%20engenheiro) |
| Paleta de materiais | Desenvolvimento de projeto | ✔ feita | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Paleta%20de%20materiais) |
| Contrato assinado | Acompanhamento de obra | ✔ feita | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Contrato%20assinado) |
| Cronograma de projeto | Acompanhamento de obra | ✔ feita | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Cronograma%20de%20projeto) |
| Notas fiscais | Acompanhamento de obra | ○ aberta | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Notas%20fiscais) |
| Orçamentos e pagamentos | Acompanhamento de obra | ○ aberta | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Or%C3%A7amentos%20e%20pagamentos) |
| Reunião pré-obra | Acompanhamento de obra | ✔ feita | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=Reuni%C3%A3o%20pr%C3%A9-obra) |
| As-Built | sem fase | ○ aberta | [aprovar / comentar](https://du.art.br/static/aprovar?projeto=Elma%20Maria&atividade=As-Built) |
<!-- aprovacoes:fim -->
