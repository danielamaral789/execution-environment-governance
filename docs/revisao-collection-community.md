# Revisão de collection community

Collection da comunidade é código de terceiro rodando dentro da rede, muitas vezes
com credencial privilegiada. Entra — mas com revisão.

## Modelo no Automation Hub

| Repositório | Quem consome | Como entra |
|---|---|---|
| certified / validated | EEs aprovadas | Sync da Red Hat |
| community-staging | Ninguém | Sync do Galaxy, quarentena |
| community-approved | EEs aprovadas | Promoção manual após revisão, por versão |

Espelhar não é aprovar. Staging é cache com quarentena; aprovado é decisão registrada.

## Critérios de revisão

### Porta de entrada
- [ ] Dono interno nomeado
- [ ] Uso específico declarado (módulos, alvos, credencial)
- [ ] Justificativa de por que certified/validated não resolve

### Automático (pipeline)
- [ ] CVE nas dependências Python
- [ ] Licença compatível
- [ ] Diff contra a versão aprovada anterior (em updates)
- [ ] Saúde do projeto: último release, mantenedor ativo, issues de segurança

### Humano (área de plataforma)
- [ ] Módulos/plugins que serão usados foram lidos
- [ ] Sem chamada de rede para fora não justificada
- [ ] Sem download de binário em tempo de execução
- [ ] Sem `shell`/`command` com entrada não tratada
- [ ] Sem leitura/exposição de credencial fora do esperado
- [ ] Sem código ofuscado

Bandeira vermelha em qualquer item humano = negação ou escalonamento, com registro.

## Aprovação

Aprova-se **versão específica + uso específico + dono + validade** (sugerido: 6 meses).
Registro em `catalogo/collections-aprovadas.yml`.

- Versão nova: revisão nova, no mínimo do diff. É no update de collection confiável
  que o ataque de supply chain costuma vir.
- Validade vencida sem renovação: collection sai do aprovado e EEs que a usam
  entram em plano de atualização ou deprecação.
- Dono saiu / ninguém usa: remove do aprovado. Catálogo sem faxina vira museu de risco.

## Negativa

Negativa aponta para o item do checklist, não para opinião de quem revisou.
Critério público protege quem revisa e ajuda quem pede a chegar preparado.
