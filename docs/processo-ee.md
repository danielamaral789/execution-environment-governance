# Processo de criação de Execution Environment

## 1. Pedido (issue)

A área solicitante abre issue pelo formulário **Solicitar Execution Environment**.
Campos obrigatórios: nome, área dona, dono interno, finalidade, nível de credencial,
collections com versão exata e justificativa para community.

Se houver collection community ainda não aprovada, o pedido de EE fica bloqueado
até a revisão da collection terminar (ver `revisao-collection-community.md`).

## 2. Manifesto (PR)

Uma pasta por EE em `execution-environments/<nome>/`:

| Arquivo | Conteúdo |
|---|---|
| `execution-environment.yml` | Imagem base oficial, versão fixada |
| `requirements.yml` | Collections com versão exata |
| `requirements.txt` | Dependências Python fixadas |
| `bindep.txt` | Dependências de sistema |
| `README.md` | Dono, finalidade, alvos, nível de credencial |

Regras: sem `latest`, sem faixa de versão aberta, sem segredo em arquivo.

## 3. Checks automáticos

A pipeline valida antes de qualquer humano olhar:

- manifesto bem formado e versões fixadas;
- toda collection existe no Automation Hub aprovado, naquela versão;
- collection community consta em `catalogo/collections-aprovadas.yml` e não expirou;
- scan de CVE nas dependências;
- nenhum segredo detectado nos arquivos.

## 4. Revisão humana

CODEOWNERS exige aprovação da área de plataforma. Quem abriu o PR não aprova o próprio PR.
O nível de credencial declarado define o rigor: escrita em produção e credencial
privilegiada recebem revisão completa; somente leitura pode ter caminho mais curto.

## 5. Build e publicação

Após merge:

1. build com `ansible-builder`, buscando collections **somente do Hub interno**;
2. scan da imagem;
3. assinatura da imagem;
4. publicação no registry interno com tag imutável (`ee-rede-cisco:1.0.0`);
5. registro da EE no AAP como código (manifesto, não clique);
6. smoke test: job mínimo importando os módulos principais.

## 6. Entrega

A área solicitante testa em homologação. Promoção para produção é troca de versão
declarada no manifesto do objeto que consome a EE — nunca sobrescrever tag.

## SLA sugerido

| Tipo de pedido | Prazo de revisão |
|---|---|
| EE só com certified/validated | 2 dias úteis |
| EE com community já aprovada | 3 dias úteis |
| Collection community nova | 5 dias úteis |

SLA publicado evita fila sem prazo — e fila sem prazo empurra a área de volta pro manual escondido.
