# Lifecycle da EE

Criar uma Execution Environment é um evento. Mantê-la segura, atualizada e
removível ao longo dos anos é o compromisso. Este documento descreve esse
ciclo completo: como a EE nasce, como ela é atualizada, quem decide, com que
prazo — e como ela morre sem virar zumbi.

## Três ciclos acoplados

Não existe um ciclo de vida só. São três, e quase todo problema nasce de
tratar apenas um deles:

| Ciclo | O que é | Onde vive |
|---|---|---|
| Definição | Manifesto da EE: base, collections, dependências | Git, `execution-environments/<nome>/` |
| Artefato | Imagem publicada, tag imutável + digest | Registry interno |
| Consumo | Quem aponta para a EE: job templates, workflows, schedules | AAP, declarado como código |

Imagem nova publicada sem saber quem consome a antiga não é atualização: é
acúmulo. Por isso o inventário de consumidores (seção própria abaixo) é
pré-requisito do lifecycle, não enfeite.

## Estados

### Da EE (definição)

```text
proposta -> em revisão -> ativa -> depreciada -> removida
                              \-> congelada -> depreciada
```

- **Ativa**: aceita atualização normal e consumidor novo.
- **Congelada**: não aceita mudança nova nem consumidor novo; só rebuild de
  segurança enquanto for possível. Entra aqui quando a base ou uma collection
  entra em fim de suporte, ou quando uma migração major está pendente além do
  prazo. É o aviso formal de que a EE está morrendo.
- **Depreciada**: data de remoção anunciada, consumidores migrando.
- **Removida**: fora do AAP e, após a retenção, fora do registry. O manifesto
  e o histórico no Git permanecem para auditoria.

### De cada versão (artefato)

```text
candidata -> publicada -> promovida -> substituída -> expirada
                              \-> revogada
```

- **Publicada**: imagem no registry, registrada no AAP ao lado da versão
  anterior — nunca por cima dela.
- **Promovida**: consumidores de produção apontando para ela.
- **Substituída**: ninguém mais deveria apontar; fica pela janela de rollback.
- **Revogada**: estado de emergência. Collection comprometida ou
  vulnerabilidade crítica explorável: a versão entra em quarentena, o Hub
  bloqueia a origem e os consumidores são migrados de forma forçada e
  assistida. Revogação não espera o ciclo normal.

## Versionamento

Semver na tag da imagem:

| Mudança | Exemplo |
|---|---|
| Rebuild de segurança / errata da base | `1.0.0` -> `1.0.1` |
| Collection ou dependência nova, sem quebra | `1.0.1` -> `1.1.0` |
| Troca de base maior / quebra de compatibilidade | `1.1.0` -> `2.0.0` |

Tag publicada nunca é sobrescrita nem reutilizada. Promoção entre ambientes
usa **o mesmo digest**: promover é trocar a versão declarada no objeto que
consome a EE, nunca rebuildar "a mesma versão" para outro ambiente — rebuild
gera artefato diferente com o mesmo nome, e aí foi testada uma coisa e subiu
outra.

## Gatilhos de atualização

EE não envelhece por calendário; envelhece por evento:

- **CVE ou errata na imagem base** -> rebuild, versão patch.
- **Correção de segurança ou update de collection** -> PR com diff revisado,
  proporcional ao risco (community sempre passa pelo diff).
- **Upgrade do AAP** -> matriz de compatibilidade entre ansible-core, Python
  e base da EE. EE que não casa com a versão nova entra em congelamento
  planejado, não em surpresa.
- **Aprovação de collection community expirando** -> revalidação; sem ela, a
  EE perde o direito de rebuild com aquela collection.
- **Dono saiu da área ou da empresa** -> sucessão obrigatória ou deprecação.
  EE órfã é EE sem responsável no incidente.
- **Sem job executado no trimestre** -> candidata a deprecação. Se ninguém
  usa, não merece rebuild, scan nem risco.

## Vulnerabilidades: quatro camadas

Nem toda vulnerabilidade de uma EE aparece no mesmo lugar, e scanner de
imagem não enxerga tudo:

| Camada | Fonte de informação | Maturidade |
|---|---|---|
| Imagem base (SO, RPM) | Erratas do fornecedor, CVE, scanner de imagem | Madura, automatizável |
| Dependências Python | Feed do PyPI, `pip-audit`, OSV | Madura, automatizável |
| Código da collection | GitHub Security Advisories do projeto, changelog, CVE do fornecedor/NVD, patch releases de certified | Fragmentada, sem feed único do ecossistema |
| Collection maliciosa/comprometida | Diff entre versões, SAST nos plugins/módulos, revisão humana | É revisão, não feed |

A armadilha: para o scanner de imagem, a collection é só um conjunto de
arquivos Python e YAML dentro da imagem — não é pacote de SO nem pacote PyPI
catalogado, então não casa com o banco de CVE dele. **Scan de imagem limpo
não significa EE segura.**

O desenho que cobre as quatro camadas:

1. **SBOM da EE incluindo as collections como componente**, mesmo que o
   scanner não case CVE nelas. O SBOM é o inventário: quando sai um advisory,
   sabe-se quais EEs têm aquela collection naquela versão.
2. **Catálogo de collections aprovadas com as fontes de monitoramento**
   registradas na aprovação: repositório, changelog, onde o projeto publica
   advisories. Sem isso, ninguém sabe onde olhar depois.
3. **Watch diário** nas fontes da camada de collection: release nova,
   changelog mencionando segurança, advisory novo, CVE novo com o nome da
   collection. Achou, abre issue/PR de atualização nas EEs afetadas.
4. **Scan diário da imagem publicada** (não só no build — CVE nova aparece em
   imagem velha) e auditoria das dependências Python.
5. **Diff e SAST a cada troca de versão de collection community**, incluindo
   procura por `validate_certs: false`, `no_log` faltando em parâmetro
   sensível, injeção de shell e desserialização insegura.

## Atualização e promoção: opt-out condicionado

O fluxo de atualização é pensado para gente ocupada: a plataforma faz o
trabalho pesado, o dono da EE só precisa se manifestar se tiver objeção — e o
silêncio só promove o que é seguro promover.

```text
oportunidade de atualização detectada
  -> EE nova construída completa e registrada no AAP, ao lado da antiga
  -> smoke test e, quando houver, job representativo em homologação
  -> dono avisado com evidência dos testes e prazo conforme o risco
  -> sem objeção no prazo: promoção automática (patch/minor seguro)
  -> com objeção: prorrogação justificada ou aceite de risco formal
```

A política é aceita já no pedido da EE, no formulário de solicitação: quem
pede sabe, desde o nascimento da EE, como ela será atualizada. Ninguém é pego
de surpresa.

### Prazo conforme o risco

| Tipo de update | Exemplo | Prazo de teste | Sem resposta no prazo |
|---|---|---|---|
| Patch de segurança | Rebuild de base, CVE corrigida | 3–7 dias conforme severidade; CVE crítica explorável, 72h | Troca automática |
| Patch de collection | `9.1.0 -> 9.1.1`, sem quebra | 7–15 dias | Troca automática |
| Minor | Collection nova ou feature, sem quebra | 15–30 dias | Troca automática só com smoke e canário verdes |
| Major / breaking | Troca de base, collection com quebra | 30+ dias | **Não troca.** Escala e exige aceite formal |

### Condições da troca automática

Silêncio promove apenas se todas as condições estiverem verdes:

- Smoke test da EE nova aprovado e, quando aplicável, job representativo da
  área executado em homologação com a EE nova.
- Aviso entregue com evidência dos testes, prazo claro, lembrete no meio do
  prazo e escalonamento ao gestor da área no fim.
- Troca feita como código: PR alterando a versão declarada dos consumidores,
  mergeado pela automação — nunca clique manual sem registro.
- Canário: troca primeiro um consumidor de baixa criticidade, observa as
  primeiras execuções, depois promove o restante.
- Fora de janela de freeze declarada pela área.
- Versão antiga disponível para rollback imediato; falha acima do normal nas
  primeiras execuções dispara rollback automático e issue para o dono.

### Objeção, prorrogação e aceite de risco

- O dono pode pedir **uma prorrogação** com justificativa.
- Se não quiser migrar mesmo assim, assina **aceite de risco com prazo de
  validade**: o risco de rodar a versão antiga ganha nome, sobrenome e data
  para acabar.
- Aceite vencido sem ação: troca automática (patch/minor) ou congelamento e
  escalonamento (major).

## Major/breaking: silêncio escala, não promove

Update major não é só "a mesma coisa mais nova": módulo removido, parâmetro
renomeado, default alterado, base e Python novos. E breaking nem sempre
quebra com erro — às vezes o job roda verde com comportamento diferente, e só
quem conhece a automação percebe. Por isso o silêncio do dono não serve como
aprovação, e o prazo é maior: a área pode precisar ajustar playbooks, não só
testar.

O fluxo:

1. A plataforma entrega o **pacote de migração**: o que mudou, consumidores
   afetados, resultado dos testes, ajustes necessários e plano de rollback.
2. O dono aprova formalmente a migração, com data combinada — **aceite de
   migração**.
3. Sem resposta ou com recusa, **escala**: gestor da área, depois gestão de
   plataforma/segurança. A decisão vira decisão de gestão, registrada.
4. Para permanecer na versão antiga, a área assina **aceite de risco** com
   validade. Os dois aceites são coisas diferentes e não se confundem:
   um autoriza trocar, o outro assume o risco de não trocar.
5. Enquanto isso, a EE antiga fica **congelada** e ganha data de fim de vida
   anunciada. Chegada a data sem decisão, a remoção acontece conforme
   anunciado, por decisão de gestão registrada — não por automação silenciosa.

Resumo da regra: **patch, o silêncio promove. Major, o silêncio escala.**

## Inventário de consumidores

Nada acima funciona sem saber quem usa cada EE. A plataforma mantém, a partir
da API do AAP, o inventário de consumidores por EE: job templates, workflows
e schedules que apontam para ela, organização dona e data da última execução.

É esse inventário que transforma deprecação de "avisar todo mundo e rezar"
em "são estes três templates, desta área, último job há 40 dias" — e que diz,
num advisory de collection, exatamente quais EEs e áreas são afetadas.

## Deprecação e remoção

1. Marcar `deprecated: true` e o prazo no README/manifesto da EE.
2. Avisar as áreas consumidoras a partir do inventário, com a EE substituta
   indicada quando houver.
3. Após o prazo: remover do AAP e, depois da janela de retenção, do registry.
4. Collections community usadas só por ela voltam para avaliação de remoção
   do catálogo de aprovadas.

### Retenção e rollback

- Versão referenciada em produção nunca é apagada.
- Versão substituída fica por uma janela de rollback — 90 dias é um começo
  razoável — durante a qual voltar é só restaurar a declaração anterior.
- Depois da janela, a imagem sai do registry; manifesto, SBOM e histórico no
  Git ficam para sempre. Auditoria precisa saber o que rodou, não precisa da
  imagem.

## Responsabilidades

| Atividade | Plataforma | Dono da EE (área) |
|---|---|---|
| Detectar oportunidade de atualização | Responsável | Informado |
| Construir, escanear e registrar a EE nova | Responsável | — |
| Smoke test e job representativo | Responsável | Fornece o job representativo |
| Validar comportamento da automação | Apoia com evidência | Responsável |
| Promoção patch/minor no prazo | Automática, com canário | Pode objetar |
| Migração major | Pacote de migração | Aceite formal e ajustes |
| Permanecer em versão antiga | Registra e cobra validade | Aceite de risco assinado |
| Sucessão quando o dono sai | Cobra | Indica novo dono |

## Faxina periódica e métricas

Trimestralmente, a plataforma revisa:

- EEs sem job executado no período;
- aprovações de community vencendo ou vencidas;
- EEs com dono que saiu da área/empresa;
- versões antigas ainda referenciadas em produção;
- aceites de risco vencidos ou vencendo.

Métricas que mostram se o lifecycle está vivo: idade média das imagens em
produção, CVEs abertas por severidade e tempo de correção, percentual de
consumidores na versão atual da EE, promoções dentro do prazo, rollbacks
pós-promoção e EEs órfãs ou sem uso. Lifecycle sem métrica vira documento
bonito; com métrica, vira operação.
