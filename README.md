# Execution Environment Governance

**EN** · [PT-BR](#português)

A reference model for governing the creation, review and lifecycle of
**Ansible Automation Platform (AAP) Execution Environments** — built for platform
teams that need supply-chain control before a self-service catalog exists.

Born from a real incident: when Ansible Galaxy went down, builds that pulled
community collections directly from the internet stopped — and the deeper question
appeared: *who reviewed the third-party code running inside our network with
privileged credentials?*

## Principles

1. **Git is the source of truth.** No EE is born from a click or a manual build.
2. **Automation Hub is the gatekeeper.** Builds never fetch collections directly from Ansible Galaxy.
3. **Community collections are welcome — with review.** Approved per specific version, with an internal owner and an expiry date.
4. **Requesters don't approve their own requests.** The platform team reviews via CODEOWNERS.
5. **Immutable tags.** No `latest` in production; a rebuild means a new version.
6. **Full lifecycle.** Creating is easy; updating, deprecating and removing are part of the process.

## Flow

```text
Issue form -> manifest PR -> automated checks
  -> platform review -> merge -> build + scan + sign
  -> internal registry -> register in AAP as code -> smoke test
```

## What's inside

```text
.github/ISSUE_TEMPLATE/   request forms (new EE, community collection approval)
.github/workflows/        automated manifest validation
catalogo/                 approved community collections (version, owner, expiry)
docs/                     process, review checklist, lifecycle, ADRs (PT-BR)
execution-environments/   one folder per EE, versioned manifest
scripts/                  validation used by the pipeline
```

## Roles

| Role | Responsibility |
|---|---|
| Requesting team | Justifies the need, names an internal owner, tests the delivered EE |
| Platform team | Reviews collections, approves manifests, owns base image, pipeline and Hub |
| Pipeline | Validates, builds, scans, signs and publishes; never decides alone |

> Reference model. Adapt team names, registry, Hub layout and SLAs before production use.
> Never commit confidential information from any company; keep examples generic.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).

## Trademarks

Red Hat, Ansible and Red Hat Ansible Automation Platform are trademarks or
registered trademarks of Red Hat, Inc. in the United States and other countries.
This is an independent community project. It is not affiliated with, sponsored
by, or endorsed by Red Hat. Product names are used only descriptively, to
identify the platform this reference model is designed to work with.

---

## Português

Modelo de referência para governar criação, revisão e lifecycle de
**Execution Environments do Ansible Automation Platform (AAP)** — pensado para
times de plataforma que precisam de controle de supply chain antes de existir
um catálogo self-service.

Nasceu de um incidente real: quando o Ansible Galaxy caiu, builds que puxavam
collections da comunidade direto da internet pararam — e apareceu a pergunta
mais profunda: *quem revisou o código de terceiro rodando dentro da nossa rede
com credencial privilegiada?*

### Princípios

1. **Git é a fonte da verdade.** Nenhuma EE nasce de clique ou build manual.
2. **Automation Hub é a porteira.** Build nunca busca collection direto no Ansible Galaxy.
3. **Collection community entra com revisão**, por versão específica, com dono interno e prazo de revalidação.
4. **Quem pede não aprova.** A área de plataforma revisa via CODEOWNERS.
5. **Tag imutável.** Nada de `latest` em produção; rebuild gera nova versão.
6. **Lifecycle completo.** Criar é fácil; atualizar, deprecar e remover fazem parte do processo.

### Fluxo

```text
Issue (formulário) -> PR do manifesto -> checks automáticos
  -> revisão da plataforma -> merge -> build + scan + assinatura
  -> registry interno -> registro no AAP como código -> smoke test
```

Detalhes em [docs/processo-ee.md](docs/processo-ee.md),
[docs/revisao-collection-community.md](docs/revisao-collection-community.md),
[docs/lifecycle.md](docs/lifecycle.md) e
[docs/integracao-portal-api.md](docs/integracao-portal-api.md) — este último
mostra como um portal abre a solicitação via API, sem mudar o processo.

### Como pedir uma EE nova

Abra uma issue usando o formulário **Solicitar Execution Environment**.
Se precisar de collection community ainda não aprovada, abra antes o formulário
**Solicitar aprovação de collection community**.

> Modelo de referência. Ajuste nomes de times, registry, Hub e prazos antes de
> usar em produção. Nunca inclua informação confidencial de nenhuma empresa;
> exemplos devem ser sempre genéricos.

### Licença

Apache License 2.0. Veja [LICENSE](LICENSE).

### Marcas

Red Hat, Ansible e Red Hat Ansible Automation Platform são marcas ou marcas
registradas da Red Hat, Inc. nos Estados Unidos e em outros países. Este é um
projeto independente da comunidade, sem afiliação, patrocínio ou endosso da
Red Hat. Os nomes de produtos são usados apenas de forma descritiva, para
identificar a plataforma com a qual este modelo de referência foi desenhado
para trabalhar.
