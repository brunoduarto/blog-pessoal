---
title: portal · Elma Maria
password: teste
unlisted: true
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

