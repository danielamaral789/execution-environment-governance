# Integração com o Ansible Automation Portal (AAP 2.7)

O Automation Portal tem um **Execution Environment Builder**: wizard visual para
criar a definição da EE escolhendo template, imagem base, collections e
dependências, com opção de publicar a definição em um repositório Git e disparar
o build.

Isso não substitui a governança deste modelo — muda a porta de entrada:

```text
Fase 1 (sem portal):  formulário no GitHub -> PR -> revisão -> build
Fase 2 (com portal):  wizard do portal     -> PR -> revisão -> build
```

O Git continua sendo a fonte da verdade. O portal é a vitrine; o PR é a porteira.

## Como configurar para não furar a governança

1. **Fontes de collection restritas ao Hub governado.** O seletor de collections
   do wizard mostra o que estiver configurado como fonte de conteúdo. Configure
   apenas os repositórios aprovados do Automation Hub privado. Fonte pública
   (Galaxy/GitHub) no seletor reabre a porta que o staging fechou.
2. **Templates curados pela plataforma.** Use templates padronizados por domínio
   (rede, cloud, Linux) com base, collections e registry pré-definidos, em vez de
   liberar "start from scratch" para todo mundo.
3. **RBAC por template.** Quem pode usar qual template é decisão da plataforma,
   não do solicitante.
4. **Publicar sempre em Git, via PR.** Definição que só existe no catálogo do
   portal ou em download local não tem revisão, histórico nem rollback.
5. **Tag imutável no destino do build.** O wizard aceita a tag que for informada;
   o padrão da casa deve ser versão semver, nunca `latest` em produção.
6. **Checks do repositório continuam valendo.** O PR gerado pelo portal passa
   pelas mesmas validações e CODEOWNERS de um PR manual.

## O que o portal não resolve sozinho

- Revisão de collection community (continua sendo processo + Hub staging).
- Lifecycle: rebuild por errata/CVE, deprecação e faxina.
- Aprovação de quem pede versus quem aprova.

Portal sem governança só automatiza a criação do problema com uma tela bonita.
