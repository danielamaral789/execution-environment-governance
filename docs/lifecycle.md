# Lifecycle da EE

## Versionamento

Semver na tag da imagem:

| Mudança | Exemplo |
|---|---|
| Rebuild de segurança / errata da base | `1.0.0` -> `1.0.1` |
| Collection ou dependência nova | `1.0.1` -> `1.1.0` |
| Troca de base maior / quebra de compatibilidade | `1.1.0` -> `2.0.0` |

Tag publicada nunca é sobrescrita nem reutilizada.

## Atualização

- Errata na base ou CVE relevante: pipeline abre PR de rebuild automaticamente;
  plataforma revisa o diff; merge gera nova versão patch.
- Update de collection: PR normal, com revisão proporcional ao risco
  (community sempre passa pelo diff).
- Quem consome atualiza trocando a versão declarada; rollback é voltar a declaração.

## Deprecação

1. Marcar `deprecated: true` e prazo no README/manifesto da EE.
2. Avisar áreas consumidoras (quem usa é conhecido pelo registro no AAP).
3. Após o prazo: remover do AAP e, depois da janela de retenção, do registry.
4. Collections community usadas só por ela voltam para avaliação de remoção do aprovado.

## Faxina periódica

Trimestral, a plataforma revisa:

- EEs sem job executado no período;
- aprovações de community vencendo ou vencidas;
- EEs com dono que saiu da área/empresa;
- versões antigas ainda referenciadas em produção.
