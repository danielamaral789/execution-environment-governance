# ADR 0001 — Hub novo governado e collection community com revisão

Status: aceita (modelo)

## Contexto

Criação de EE hoje é manual, cada área faz a sua. A indisponibilidade do Ansible
Galaxy expôs dependência de serviço público e o risco de collection community
entrar sem revisão em ambiente com credencial privilegiada.

## Decisão

- Novo Automation Hub governado desde o início, com repositórios separados por
  nível de confiança (certified/validated, community-staging, community-approved).
- Collection community entra somente com revisão, por versão específica,
  com dono interno e validade.
- Somente a área de plataforma mexe em EE; áreas pedem via formulário e PR.
- Sem catálogo self-service na primeira fase: GitHub é a porta de entrada.
  Quando o catálogo chegar, ele abre o mesmo PR por trás.

## Consequências

Positivas: trilha de auditoria completa, build independente do Galaxy,
critério público de aprovação, caminho pronto para o catálogo.

Negativas: área de plataforma vira porteira e precisa de SLA e automação
para não virar gargalo; revisão de community consome capacidade do time.

## Alternativas descartadas

- Proibir community: empurra uso para a sombra, sem visibilidade.
- Sync automático do Galaxy para consumo direto: espelho sem curadoria,
  risco interno com carimbo de aprovado.
- Cada área mantém sua EE: sem governança, sem lifecycle, sem resposta a CVE.
