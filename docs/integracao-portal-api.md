# Integração via API: portal criando a solicitação de EE

Um portal (Automation Portal, portal interno, ServiceNow, formulário próprio)
pode abrir a solicitação de Execution Environment sem que ninguém precise
preencher o formulário do GitHub — e **sem mudar nada do processo que já
existe**. A issue nasce igual à que o formulário gera, entra na mesma triagem,
com as mesmas labels, e segue o mesmo fluxo de
[processo-ee.md](processo-ee.md).

## O princípio

O formulário de issue (`.github/ISSUE_TEMPLATE/solicitar-ee.yml`) é só a
interface para humanos. A API do GitHub **não chama o formulário**: ela cria a
issue direto, recebendo título, corpo em Markdown e labels.

Portanto, o contrato é simples: **o portal gera o corpo da issue no mesmo
formato que o formulário gera** — mesmos títulos `###`, mesmos campos. Para
quem tria e para qualquer automação que leia a issue depois, não faz diferença
se ela veio de uma pessoa clicando ou de um portal via API.

```text
Fase 1 (hoje):    formulário no GitHub ──────────────┐
                                                     ├─> issue [EE] -> triagem
Fase 2 (portal):  portal -> backend -> API GitHub ───┘      -> PR -> revisão
                                                            -> build -> ...
```

O Git continua sendo a fonte da verdade e a issue continua sendo a porta de
entrada do pedido. O portal é só mais uma vitrine — veja também
[portal-aap.md](portal-aap.md).

## Endpoint

```http
POST https://api.github.com/repos/{owner}/{repo}/issues
Authorization: Bearer <token>
Accept: application/vnd.github+json
X-GitHub-Api-Version: 2022-11-28
Content-Type: application/json
```

Em GitHub Enterprise Server, a base muda para
`https://{host}/api/v3/repos/{owner}/{repo}/issues`. O payload é o mesmo.

Resposta de sucesso: `201 Created`, com `number` e `html_url` da issue. O
portal deve guardar os dois e mostrar o link para o solicitante — é lá que a
conversa de triagem acontece.

## Autenticação: GitHub App, nunca PAT

- Crie uma **GitHub App** própria para a integração, instalada **somente**
  neste repositório, com uma única permissão: **Issues: Read and write**.
- O **backend** do portal gera o installation token e faz a chamada. Token
  nunca aparece no frontend, nunca vai para o navegador do solicitante.
- Nada de Personal Access Token de uma pessoa: quando ela sair da empresa ou o
  token expirar, a integração quebra — e a auditoria aponta para a pessoa
  errada.

Consequência disso: **o autor da issue é a GitHub App, não o solicitante.**
Por isso o corpo precisa identificar quem pediu (ver abaixo), e esse dado vem
da sessão autenticada do portal (OIDC/SSO), nunca de texto livre digitado no
formulário.

## Payload

```json
{
  "title": "[EE] ee-rede-cisco",
  "labels": ["ee", "triagem"],
  "body": "..."
}
```

- `title`: sempre `[EE] <nome-da-ee>`, igual ao prefixo do formulário.
- `labels`: `ee` e `triagem`, as mesmas do formulário. As labels precisam já
  existir no repositório. Atenção: sem permissão suficiente, o GitHub
  **descarta labels silenciosamente** — confira as labels na resposta do
  `201` e trate ausência como erro de integração, não como sucesso.
- `body`: Markdown no formato da seção seguinte.

## Corpo da issue (formato do formulário)

```markdown
### Nome da EE

ee-rede-cisco

### Área dona

Redes

### Dono interno responsável

nome.sobrenome

### Finalidade

Automação de backup de configuração dos switches, contra o parque de rede
corporativa, execução diária.

### Nível de credencial que vai rodar

Somente leitura

### Collections necessárias (nome e versão exata)

cisco.ios == 9.1.0 (certified)

### Justificativa para collection community

não se aplica

### Dependências Python e de sistema

Nenhuma

### Urgência

Normal (segue SLA de revisão)

### Ciência

- [X] Sou o dono interno desta EE e respondo pela renovação das aprovações
- [X] Entendo que versão nova de collection community exige nova revisão
- [X] Aceito a política de atualização da EE (promoção automática de patch/minor seguro após prazo de teste sem objeção; major exige aceite formal)

---

Solicitante: nome.sobrenome (via portal, autenticado por SSO)
```

### Metadados estruturados (recomendado)

Além do texto legível, inclua um comentário HTML no fim do corpo com os dados
estruturados. Ele não aparece na issue renderizada e permite que automações
leiam os campos sem parsear Markdown:

```markdown
<!-- ee-request:v1
{
  "solicitacao_id": "portal-2026-000123",
  "origem": "portal",
  "solicitante": "nome.sobrenome",
  "nome_ee": "ee-rede-cisco",
  "area_dona": "Redes",
  "dono_interno": "nome.sobrenome",
  "privilegio": "somente-leitura",
  "collections": [
    { "nome": "cisco.ios", "versao": "9.1.0", "origem": "certified" }
  ],
  "urgencia": "normal"
}
-->
```

Regras para esse bloco: JSON válido, sem `-->` dentro de nenhum valor (escape
ou rejeite na validação) e versionado (`ee-request:v1`) para evoluir sem
quebrar leitores antigos.

## Validação é responsabilidade do portal

A API **não aplica** as regras do formulário: `required: true`, dropdowns e
checkboxes só existem na interface web. Se o portal mandar campo vazio, a
issue nasce torta e volta para triagem. O backend do portal replica as
regras:

| Campo | Regra |
|---|---|
| Nome da EE | Obrigatório, padrão `ee-<domínio>-<finalidade>`, minúsculas e hífen: `^ee-[a-z0-9]+(-[a-z0-9]+)+$` |
| Área dona | Obrigatório |
| Dono interno | Obrigatório, pessoa identificável (não caixa genérica) |
| Finalidade | Obrigatório: o que roda, contra quais alvos, com que frequência |
| Nível de credencial | Um de: somente leitura, escrita em homologação, escrita em produção, credencial privilegiada/administrativa |
| Collections | Uma por linha, nome e **versão exata** fixada, marcando certified/validated/community. Sem versão = rejeitar |
| Justificativa community | Obrigatório se houver collection community; senão, `não se aplica` |
| Dependências | Opcional; quando houver, pacotes com versão fixada |
| Urgência | Normal ou alta (alta exige justificativa) |
| Ciência | Os dois aceites precisam estar marcados no portal antes de enviar |

E mais três cuidados de entrada:

1. **Sem segredo na issue.** Senha, token e chave nunca entram no pedido — a
   issue é registro permanente e visível para quem tem acesso ao repo.
2. **Neutralizar Markdown do usuário.** Texto livre não pode injetar títulos
   `###` falsos (quebraria a leitura dos campos), menções `@time` em massa
   nem fechar o comentário de metadados. Escape ou sanitize no backend.
3. **Solicitante vem da sessão.** Nome e identidade saem do SSO do portal,
   não de campo editável.

## Idempotência: retry não pode duplicar issue

Portal com timeout vai tentar de novo, e cada tentativa bem-sucedida cria uma
issue nova. Para não duplicar:

1. O portal gera um `solicitacao_id` único por pedido e o grava no seu banco
   com constraint de unicidade **antes** de chamar a API.
2. O ID vai no bloco de metadados da issue.
3. Em retry, o portal primeiro verifica se já existe issue com aquele ID
   (pelo número guardado, ou buscando o ID no repositório) e só cria se não
   existir. Busca no GitHub tem atraso de indexação, então o registro no
   banco do portal é a fonte primária; a busca é rede de segurança.
4. Retry com backoff só para erro de rede, `429` e `5xx`. Erro `422`
   (validação) e `401`/`403` (permissão) não se resolvem tentando de novo:
   registre, alerte e devolva erro claro para o solicitante.

## Acompanhamento: webhook de volta para o portal

Para o solicitante não precisar ficar olhando o GitHub, configure um webhook
da GitHub App para eventos de `issues` e reflita o estado no portal: issue
fechada, label de aprovação/rejeição aplicada, comentário novo. Valide a
assinatura do webhook (`X-Hub-Signature-256`) antes de processar qualquer
evento.

## Alternativas consideradas e descartadas

- **`repository_dispatch` / `workflow_dispatch`**: disparar um workflow que
  cria a issue. Adiciona uma peça móvel sem ganho: a issue continua sendo o
  registro, e o workflow vira mais um lugar para manter validação e formato.
  Só faria sentido se a criação precisasse de lógica que só roda dentro do
  GitHub Actions.
- **Portal criando o PR direto, sem issue**: pula a triagem e mistura pedido
  com implementação. Quem pede não aprova — e também não deveria abrir o PR
  do próprio pedido sem passar pela revisão do pedido.

## Checklist de implantação

- [ ] GitHub App criada, instalada só neste repo, permissão só `Issues: write`
- [ ] Labels `ee` e `triagem` existem no repositório
- [ ] Backend do portal valida todos os campos da tabela acima
- [ ] Corpo gerado no formato do formulário + bloco `ee-request:v1`
- [ ] Solicitante injetado a partir da sessão SSO
- [ ] `solicitacao_id` único com idempotência testada (retry não duplica)
- [ ] Resposta `201` conferida: número, URL e labels presentes
- [ ] Webhook de `issues` com validação de assinatura (opcional, recomendado)
- [ ] Teste de ponta a ponta com uma solicitação fictícia, depois fechar a
      issue de teste como `not planned`
