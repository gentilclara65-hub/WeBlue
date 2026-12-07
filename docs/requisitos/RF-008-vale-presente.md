# RF-008 — Vale-Presente

## Integrantes

- Carolina Gentil Cavalcante de Lima — carolina57935596@edu.df.senac.br
- Clara Gentil Cavalcante de Lima — clara57935706@edu.df.senac.br
- Maria Jeovana Silva Sales — maria59011916@edu.df.senac.br
- Matheus David Borges Soares — matheus57132436@edu.df.senac.br

---

## 1. Identificação

- **ID:** RF-008
- **Título:** Vale-presente automático nas compras acima de R$ 299,90 e gestão dos vales
- **Tipo:** Requisito funcional
- **Prioridade:** Média
- **Complexidade:** 5 story points
- **Última atualização:** 07/12/2026

### a) URL da aplicação (deploy online)

- **Deploy:** https://weblue-rho.vercel.app
- **Telas deste RF:** https://weblue-rho.vercel.app/vale-compras (campanha e **Meus vales-presente**) e https://weblue-rho.vercel.app/checkout (onde o vale é gerado)
- **Plataforma:** Vercel (região `gru1`)
- **Acesso:** público. Para comprar, crie uma conta em https://weblue-rho.vercel.app/cadastro e faça login.

### b) Banco de dados online

- **BD:** PostgreSQL no Neon
- **Link:** ⚠️ PREENCHER com o link do projeto no console do Neon (`https://console.neon.tech/app/projects/<id-do-projeto>`)
- **Acesso:** leitura para o professor (prof.edilberto.silva@gmail.com)
- **Tabela principal:** `vales_presente` (chaves estrangeiras para `clientes` e, nos vales automáticos, para `pedidos`)

### c) Repositório GitHub

- **Repositório:** https://github.com/gentilclara65-hub/WeBlue
- **Branch principal:** `main`
- **Arquivos deste RF:**
  - Regra do vale automático: `src/backend/app/services/vales.py` (chamada pelo checkout em `src/backend/app/routers/pedidos.py`)
  - Backend: `src/backend/app/routers/vales_presente.py`, `src/backend/app/schemas/vale_presente.py`, `src/backend/app/models/vale_presente.py`
  - Frontend: `src/frontend/vale-compras.html`, `src/frontend/js/vale-compras.js`, `src/frontend/css/vale-compras.css`, `src/frontend/js/checkout.js` (mensagem com o código do vale)
  - Banco: `database/rf-008-vale-presente-ddl.sql` e migrações `006_vales_endereco.py` e `007_pedido_vale.py`
  - API: `docs/api/swagger.json` (tag **RF-008 Vale-Presente** e resposta do checkout)
  - Testes: `src/backend/tests/test_rf006_rf007_rf008.py`

---

## 2. Descrição e Atores

### 2.1 Descrição

O RF-008 tem duas partes que usam a mesma tabela e o mesmo formato de código.

**Parte 1 — Vale automático (regra principal).** Toda compra finalizada no checkout com valor total **acima de R$ 299,90** gera automaticamente um vale-presente de **R$ 149,90** para o cliente que comprou. O vale vale por **90 dias** e recebe um código no formato `VALE-` seguido de **8 caracteres** (letras e números, **sem as letras O e I**), por exemplo `VALE-7KQ2M9XA`. A resposta do checkout traz o código, o valor e a validade, a tela de confirmação mostra o vale ao cliente e ele fica na lista **Meus vales-presente**. O valor considerado é o total pago, depois do desconto do cupom (RF-007): uma compra de R$ 330,00 com um cupom que a leva a R$ 264,00 não gera vale. Uma compra de exatamente R$ 299,90 também não gera; R$ 299,91 gera.

**Parte 2 — Compra avulsa.** Na página `/vale-compras` o cliente também pode comprar um vale para presentear outra pessoa: escolhe o valor (de R$ 25,00 a R$ 1.000,00), informa nome e e-mail de quem vai receber, escreve uma mensagem opcional e escolhe PIX ou cartão (pagamento simulado). O código segue o mesmo formato e a validade também é de 90 dias.

Em ambos os casos o vale aparece em **Meus vales-presente**, com código, valor, saldo, destinatário, mensagem e validade. Enquanto o vale não foi utilizado, o comprador pode corrigir nome, e-mail ou mensagem e pode cancelar o vale avulso (estorno simulado). Vales já utilizados, mesmo que em parte, não podem ser alterados nem cancelados.

Quando o cliente cancela um pedido ainda não enviado (RF-006), o vale gerado por esse pedido é cancelado junto. Se o cliente já usou parte desse vale, o pedido não pode mais ser cancelado.

**Usando o vale como pagamento.** No checkout o cliente pode informar o código do vale (campo opcional **Vale-presente**). O sistema confere se o código existe, se o vale está `ATIVO` e dentro da validade e abate o saldo do total da compra, já com o cupom: se o saldo cobre tudo, o pedido sai com total R$ 0,00; se não cobre, o vale fica `USADO` (saldo zero) e a diferença é paga em PIX ou cartão. O vale é consumido na mesma transação do pedido, com o registro bloqueado, então dois pedidos simultâneos não usam o mesmo saldo e um pedido recusado não gasta o vale. Código inexistente, esgotado ou expirado responde 400 sem criar pedido nem mexer no estoque. Ao cancelar um pedido pago com vale, o saldo volta ao vale (e ele volta a `ATIVO` se ainda estiver na validade). O valor que conta para ganhar um novo vale (acima de R$ 299,90) é o que o cliente efetivamente paga depois de cupom e vale, para que um vale não gere outro vale. Quem tem o código pode usá-lo (o vale funciona como presente); por isso o código é aleatório (32^8 combinações) e não é exibido em mais nenhum lugar além das telas do próprio cliente.

### 2.2 Benefícios para o negócio

- Fideliza: quem gasta mais ganha um motivo concreto para voltar à loja.
- Aumenta o valor médio dos pedidos, já que a promoção começa acima de R$ 299,90.
- Nova fonte de receita antecipada, com a compra avulsa em datas comemorativas.
- Atrai novos clientes: quem recebe o vale conhece a loja.
- Controle financeiro: saldo, status e validade por vale, e o pedido de origem registrado.
- Reforça a campanha "Seu carinho merece um presente!" já divulgada na página.

### 2.3 Atores

#### Cliente (autenticado)

- **Papel:** comprar, receber o vale automático, consultar, alterar o destinatário e cancelar os próprios vales.
- **Permissões:** Create, Read, Update, Delete — **somente nos vales dele**.
- **Acesso:** `/checkout` e `/vale-compras`.

#### Visitante

- **Papel:** conhecer a campanha.
- **Permissões:** nenhuma na API; a tela pede login para comprar.

#### Destinatário

- **Papel:** pessoa presenteada; recebe o código do comprador.
- **Permissões:** nenhuma na API nesta versão.

#### Sistema WeBlue

- **Papel:** decidir se a compra gera vale, gerar o código, definir valor e validade, e controlar saldo e status. O cliente nunca informa o valor nem o código do vale automático.

### 2.4 Matriz de permissões CRUD

| Operação | Endpoint | Dono do vale | Outro cliente | Visitante |
|---|---|:---:|:---:|:---:|
| Create (automático) | `POST /api/pedidos/checkout` (compra acima de R$ 299,90) | ✅ | ✅ (para si) | ❌ (401) |
| Create (avulso) | `POST /api/vales-presente` | ✅ | ✅ (para si) | ❌ (401) |
| Read (lista) | `GET /api/vales-presente` | ✅ os seus | ✅ só os dele | ❌ (401) |
| Read (detalhe) | `GET /api/vales-presente/{id}` | ✅ | ❌ (404) | ❌ (401) |
| Update | `PUT /api/vales-presente/{id}` | ✅ se não usado | ❌ (404) | ❌ (401) |
| Delete | `DELETE /api/vales-presente/{id}` | ✅ se não usado | ❌ (404) | ❌ (401) |
| Delete (com o pedido) | `DELETE /api/pedidos/{id}` | ✅ se o vale não foi usado | ❌ (404) | ❌ (401) |

### 2.5 Validações

- Vale automático: total do pedido **maior que** R$ 299,90 (comparação com `Decimal`, sem erro de arredondamento).
- Vale avulso: valor entre R$ 25,00 e R$ 1.000,00, com até 2 casas decimais.
- Nome do destinatário obrigatório, de 2 a 120 caracteres.
- E-mail do destinatário obrigatório e em formato válido (convertido para minúsculas).
- Mensagem opcional, até 300 caracteres (contador na tela).
- Forma de pagamento `PIX` ou `CARTAO`.
- Alteração e cancelamento só com status `ATIVO` e saldo igual ao valor.

---

## 3. Casos de Uso, Regras de Negócio e Requisitos Não Funcionais

### UC-008a — Receber o vale automático ao comprar

**Pré-condições**

- Cliente com conta ativa e autenticado, com itens no carrinho (RF-006).

**Fluxo principal**

1. O cliente monta um carrinho de R$ 400,00 e vai ao checkout.
2. Informa endereço e forma de pagamento e clica em **Finalizar compra** (`POST /api/pedidos/checkout`).
3. O servidor valida os itens com os preços do banco, aplica o cupom (se houver), simula o pagamento e calcula o total pago.
4. Como o total é maior que R$ 299,90, o servidor gera o vale na mesma transação do pedido: valor R$ 149,90, saldo igual ao valor, status `ATIVO`, validade de hoje + 90 dias, código `VALE-` + 8 caracteres e `pedido_id` do pedido.
5. A resposta (201) traz `pedido.vale_gerado` com `codigo`, `valor` e `validade`.
6. A tela mostra "Parabéns! Você ganhou um vale-presente de R$ 149,90", com o código e a data de validade, e leva o cliente a **Meus pedidos**.
7. O vale aparece em **Meus vales-presente** em `/vale-compras`.

**Pós-condições**

- Pedido e vale gravados juntos; se o pedido falhar, nenhum vale é criado.
- `vales_presente.pedido_id` aponta para o pedido de origem.

**Fluxos alternativos**

- **FA-01 — Total até R$ 299,90:** a compra é concluída normalmente e `vale_gerado` vem `null`.
- **FA-02 — Cupom reduz o total:** vale só se o total **depois do desconto** ficar acima de R$ 299,90.
- **FA-03 — Pedido recusado** (estoque insuficiente, cupom inválido, produto inativo): nenhum pedido nem vale é gravado.
- **FA-04 — Cancelamento do pedido:** o vale do pedido é excluído junto; se já foi usado em parte, o cancelamento responde 400.

### UC-008b — Comprar e gerenciar vale avulso

**Pré-condições**

- Cliente com conta ativa e autenticado.

**Fluxo principal**

1. O cliente abre `/vale-compras` e clica em **Comprar vale** no menu.
2. A lista **Meus vales-presente** carrega (`GET /api/vales-presente`); sem vales, mostra "Você ainda não comprou nenhum vale-presente."
3. Informa o valor `149.90`.
4. Informa o nome e o e-mail de quem vai receber; cada campo fica verde quando válido e vermelho com a mensagem do erro quando inválido.
5. Escreve a mensagem (opcional) e acompanha o contador de caracteres.
6. Escolhe PIX ou cartão.
7. Clica em **Comprar vale-presente**; o botão mostra *Processando pagamento…*.
8. O sistema valida o token e os dados, simula o pagamento, gera o código, define saldo e validade e grava o vale (`POST` → 201).
9. Aparece "Vale-presente comprado! Código: VALE-…" e o vale entra na lista.
10. Para corrigir o destinatário, clica em **Editar destinatário**, altera e clica em **Salvar alterações** (`GET /{id}` e `PUT /{id}` → 200).
11. Para cancelar, clica em **Cancelar vale** e confirma (`DELETE /{id}` → 204); o vale some da lista e do banco.

**Pós-condições**

- Vale gravado em `vales_presente` com código único, saldo igual ao valor, status `ATIVO` e validade de 90 dias.
- Data e hora de criação registradas pelo banco.
- Alterações e cancelamentos refletidos imediatamente na lista e no banco.

**Fluxos alternativos**

- **FA-01 — Não autenticado:** a tela esconde o formulário e mostra "Para comprar e acompanhar seus vales, entre na sua conta"; a API responde 401.
- **FA-02 — Valor fora da faixa:** "O valor mínimo é R$ 25,00." ou "O valor máximo é R$ 1.000,00."; a API responde 422.
- **FA-03 — E-mail inválido:** "Digite um e-mail válido, como nome@exemplo.com."; API 422.
- **FA-04 — Vale já utilizado:** editar ou cancelar responde 400 "Este vale já foi utilizado…"; os botões não aparecem para esse vale.
- **FA-05 — Vale de outro cliente:** GET, PUT ou DELETE responde 404 "Vale-presente não encontrado."
- **FA-06 — Sessão expirada durante a operação:** 401; a tela mostra o aviso e pede novo login.

### Exemplos

**Vale automático.** Maria compra 4 unidades de um produto de R$ 100,00 (total R$ 400,00) no PIX. O pedido é gravado e o checkout devolve um vale de R$ 149,90 com o código `VALE-7KQ2M9XA`, válido por 90 dias. Se ela tivesse comprado 2 unidades (R$ 200,00), não haveria vale.

**Vale avulso.** Maria compra um vale de R$ 149,90 no PIX para "Ana Souza" (ana@exemplo.com) com a mensagem "Feliz aniversário!". O sistema gera um código como `VALE-XXXXXXXX`, válido por 90 dias. Maria percebe que o presente é para Beatriz, edita o nome e o e-mail; valor e código continuam os mesmos.

### Regras de negócio

- **RN-01:** Compra com total pago **acima de R$ 299,90** gera automaticamente um vale de **R$ 149,90**.
- **RN-02:** O código é `VALE-` + 8 caracteres de um alfabeto de letras e números sem O e I (nem 0 e 1, que se confundem com eles), gerado pelo servidor com gerador criptográfico e único.
- **RN-03:** A validade é de **90 dias** a partir da geração ou da compra.
- **RN-04:** No início, o saldo é igual ao valor e o status é `ATIVO`.
- **RN-05:** O total considerado é o valor pago, depois do desconto do cupom; R$ 299,90 exatos não geram vale.
- **RN-06:** O vale automático nasce na mesma transação do pedido: se o pedido falha, o vale não existe.
- **RN-07:** O cliente só vê, altera e cancela os vales dele.
- **RN-08:** Depois da geração, só nome, e-mail e mensagem do destinatário podem mudar.
- **RN-09:** Vale parcialmente ou totalmente utilizado não pode ser alterado nem cancelado, e impede o cancelamento do pedido que o gerou.
- **RN-10:** O vale avulso aceita valores de R$ 25,00 a R$ 1.000,00. O pagamento é simulado; nenhum dado de cartão é coletado ou armazenado.

### Requisitos não funcionais

- **RNF-01:** Tela responsiva em 320 px, 768 px e 1024 px ou mais (formulário e lista lado a lado no desktop, empilhados no celular).
- **RNF-02:** Checkout com vale concluído em menos de 2 segundos (a geração faz uma consulta e uma inserção).
- **RNF-03:** Compatível com Chrome, Firefox, Safari e Edge.
- **RNF-04:** Códigos com 8 caracteres aleatórios de um alfabeto de 32 símbolos (32⁸ ≈ 1,1 trilhão de combinações), com unicidade garantida no banco.
- **RNF-05:** Mensagens em português, avisos com `role="status"` e campos com `aria-invalid`.
- **RNF-06:** Regras de valor, saldo e status reforçadas no banco com `CHECK`.

---

## 4. Protótipo Funcional (CRUD)

**Aplicação:** https://weblue-rho.vercel.app/vale-compras (após login) e https://weblue-rho.vercel.app/checkout

| Operação | Ação na interface | Método | Endpoint | Status |
|---|---|---|---|---|
| Create (automático) | **Finalizar compra** acima de R$ 299,90 | `POST` | `/api/pedidos/checkout` | `201` (com `vale_gerado`) |
| Create (avulso) | Formulário → **Comprar vale-presente** | `POST` | `/api/vales-presente` | `201` / `400` / `422` |
| Read | Lista **Meus vales-presente** | `GET` | `/api/vales-presente` | `200` |
| Read (detalhe) | **Editar destinatário** carrega o formulário | `GET` | `/api/vales-presente/{id}` | `200` / `404` |
| Update | **Salvar alterações** | `PUT` | `/api/vales-presente/{id}` | `200` / `400` / `404` / `422` |
| Delete | **Cancelar vale** → confirmar | `DELETE` | `/api/vales-presente/{id}` | `204` / `400` / `404` |
| Delete (com o pedido) | **Cancelar pedido** em Meus pedidos | `DELETE` | `/api/pedidos/{id}` | `204` / `400` |

- **Documentação da API (obrigatória):** `docs/api/swagger.json` (OpenAPI 3.0.3, tag *RF-008 Vale-Presente* e resposta do checkout com `vale_gerado`), cópia em `docs/requisitos/api/swagger.json`. Documentação interativa: https://weblue-rho.vercel.app/docs.
- **DDL:** `database/rf-008-vale-presente-ddl.sql`.
- **Estados de tela:** vazio ("Você ainda não comprou nenhum vale-presente."), carregando ("Carregando seus vales…", "Processando pagamento…", "Cancelando…"), erro (faixa e bordas vermelhas), sucesso (faixa verde com o código e, no checkout, o aviso "Parabéns! Você ganhou um vale-presente…"), preenchido (cartões dos vales).
- **Testes automatizados** (`src/backend/tests/test_rf006_rf007_rf008.py`):
  - Vale automático: `test_rf008_compra_acima_de_299_90_gera_vale_automatico`, `test_rf008_limite_exato_de_299_90_nao_gera_vale`, `test_rf008_um_centavo_acima_do_limite_gera_vale`, `test_rf008_compra_abaixo_do_limite_nao_gera_vale`, `test_rf008_vale_considera_o_total_pago_depois_do_cupom`, `test_rf008_codigos_dos_vales_sao_unicos`, `test_rf008_pedido_recusado_nao_gera_vale`, `test_rf008_vale_automatico_pertence_so_ao_cliente_da_compra`, `test_rf008_cancelar_pedido_cancela_o_vale_gerado`, `test_rf008_pedido_com_vale_ja_usado_nao_pode_ser_cancelado`.
  - Vale avulso: `test_rf008_crud_completo_do_vale`, `test_rf008_validacoes_e_isolamento`.

---

## 5. Arquitetura e Decisões

### 5.1 Diagrama

```mermaid
flowchart LR
    subgraph Navegador
        CK[checkout.js<br/>mostra o vale gerado]
        T[vale-compras.html<br/>vale-compras.js]
    end

    subgraph Vercel["Vercel — FastAPI"]
        RP[routers/pedidos.py<br/>checkout]
        SV[services/vales.py<br/>regra, código e validade]
        R[routers/vales_presente.py]
        AU[exigir_cliente_autenticado<br/>JWT do cliente]
    end

    DB[(Neon PostgreSQL<br/>pedidos · vales_presente → clientes e pedidos)]

    CK -- "POST /api/pedidos/checkout (Bearer)" --> RP
    RP --> AU
    RP -- "total pago maior que 299,90?" --> SV
    SV -- "INSERT vale (mesma transação)" --> DB
    RP -- "INSERT pedido e itens" --> DB
    T -- "POST/GET/PUT/DELETE /api/vales-presente (Bearer)" --> R
    R --> AU
    R --> SV
    R -- SQLAlchemy --> DB
```

### 5.2 Fluxo de dados (vale automático)

```mermaid
sequenceDiagram
    actor Cliente
    participant UI as checkout.js
    participant API as FastAPI (pedidos.py)
    participant SV as services/vales.py
    participant BD as Neon

    Cliente->>UI: Finalizar compra (total R$ 400,00)
    UI->>API: POST /api/pedidos/checkout + Bearer JWT
    API->>BD: SELECT produtos FOR UPDATE, UPDATE estoque
    API->>BD: INSERT pedido e itens (flush)
    API->>SV: gerar_vale_da_compra(pedido, cliente)
    alt total pago > 299,90
        SV->>BD: SELECT código já existe? (sorteia outro se sim)
        SV->>BD: INSERT vales_presente (149,90 · 90 dias · pedido_id)
        SV-->>API: vale
    else total até 299,90
        SV-->>API: nenhum vale
    end
    API->>BD: COMMIT (pedido e vale juntos)
    API-->>UI: 201 {pedido, vale_gerado}
    UI-->>Cliente: confirmação com código e validade do vale
```

### 5.3 Fluxo de dados (compra avulsa)

```mermaid
sequenceDiagram
    actor Cliente
    participant UI as vale-compras.js
    participant API as FastAPI
    participant BD as Neon

    Cliente->>UI: preenche e clica em Comprar
    UI->>UI: valida campos (bordas verde/vermelha)
    UI->>API: POST /api/vales-presente + Bearer JWT
    API->>API: valida token e corpo (Pydantic)
    API->>API: simula pagamento
    API->>BD: SELECT código já existe? (gera outro se sim)
    API->>BD: INSERT vales_presente
    API-->>UI: 201 Created {vale}
    UI->>API: GET /api/vales-presente
    API-->>UI: 200 lista atualizada
```

### 5.4 Padrão de projeto

Camadas (MVC adaptado a API REST), igual aos demais RFs: modelo SQLAlchemy, rota FastAPI como controlador, schemas Pydantic como contrato de entrada e tela em HTML + JavaScript. A regra do vale fica em um serviço (`services/vales.py`), no mesmo padrão de `services/cupons.py`, e é chamada pelo checkout. A autenticação e a simulação de pagamento são reaproveitadas do RF-006 (`exigir_cliente_autenticado` e `simular_pagamento`).

### 5.5 Decisões de arquitetura (ADRs)

- **ADR-001 — Código gerado no servidor com `secrets`.** Gerador criptográfico em vez de `random` ou id sequencial, para que ninguém descubra códigos válidos por tentativa.
- **ADR-002 — Saldo separado do valor.** Permite uso parcial futuro e serve de regra simples para bloquear alteração e cancelamento de vales já utilizados (`saldo < valor`).
- **ADR-003 — PUT altera só o destinatário.** Mudar o valor depois do pagamento exigiria novo pagamento ou estorno parcial; por isso o valor é imutável.
- **ADR-004 — Cancelamento como exclusão física.** O pagamento é simulado e o vale não usado não tem histórico a preservar; o guia pede que o registro saia da lista e do banco.
- **ADR-005 — Reuso da autenticação do cliente (JWT).** O vale pertence ao cliente do token; o id do comprador nunca vem do corpo da requisição.
- **ADR-006 — Status como texto com `CHECK`.** Mais simples de migrar entre MySQL local e PostgreSQL do que um tipo `ENUM` nativo.
- **ADR-007 — Vale automático na mesma transação do pedido.** O vale é criado depois do `flush` do pedido e antes do `commit`: se algo falhar, o `rollback` desfaz pedido, estoque e vale juntos, e ninguém recebe vale de uma compra que não existiu.
- **ADR-008 — Regra com `Decimal` e total pago.** Dinheiro em `Decimal` evita erro de ponto flutuante no limite de R$ 299,90; usar o total depois do cupom impede que o desconto seja combinado com o vale para gerar prejuízo.
- **ADR-009 — Coluna `pedido_id` opcional.** Liga o vale automático ao pedido de origem (para cancelar junto e auditar) sem impedir a compra avulsa, que não tem pedido.

---

## 6. Segurança (OWASP Top 10)

Os testes abaixo foram executados com `pytest` contra um banco SQLite em memória, usando o código desta versão (`40 passed`). Eles não criam dados no Neon.

### Controle 1 — Isolamento entre clientes (A01: Broken Access Control / IDOR)

- **Risco:** um cliente trocar o id na URL e ver o código de um vale de outra pessoa, ou cancelá-lo.
- **Implementação:** o `cliente_id` vem somente do token JWT. Detalhe, alteração e exclusão conferem se o vale pertence a esse cliente; caso contrário respondem 404. A listagem filtra pelo cliente do token.
- **Teste:** o cliente 1 comprou um vale; o cliente 2 tentou `GET` e `DELETE` nesse id e recebeu 404 nas duas chamadas, e a lista dele veio vazia (`total: 0`). Sem token, `POST /api/vales-presente` retornou 401 (`test_rf008_validacoes_e_isolamento`). Para o vale automático, o cliente 2 não viu o código do vale gerado para o cliente 1 (`test_rf008_vale_automatico_pertence_so_ao_cliente_da_compra`).

### Controle 2 — Vale gerado só pelo servidor (A04: Insecure Design / A08: Software and Data Integrity Failures)

- **Risco:** o cliente forçar a criação de um vale enviando valor, código ou "gerar vale" no corpo do checkout, ou obter vale em compra que não passou do limite.
- **Implementação:** o corpo do checkout não tem nenhum campo de vale; o servidor decide com base no total que ele mesmo calculou com os preços do banco. A comparação é `total > 299.90` em `Decimal`, depois do cupom, e o vale é criado na mesma transação do pedido.
- **Teste:** R$ 299,90 exatos não geraram vale (`test_rf008_limite_exato_de_299_90_nao_gera_vale`); R$ 299,91 gerou (`test_rf008_um_centavo_acima_do_limite_gera_vale`); R$ 330,00 com cupom que baixou o total a R$ 264,00 não gerou (`test_rf008_vale_considera_o_total_pago_depois_do_cupom`); pedido recusado por estoque (400) não deixou vale nenhum no banco (`test_rf008_pedido_recusado_nao_gera_vale`).

### Controle 3 — Código imprevisível (A04: Insecure Design / A02: Cryptographic Failures)

- **Risco:** códigos sequenciais ou de baixa aleatoriedade permitirem adivinhar vales de terceiros.
- **Implementação:** 8 caracteres sorteados com `secrets.choice` (gerador criptográfico do sistema) em um alfabeto de 32 símbolos sem O e I, depois do prefixo `VALE-`; o banco garante unicidade com `UNIQUE`, e o servidor sorteia de novo em caso de colisão.
- **Teste:** todos os códigos gerados nos testes casam com a expressão `VALE-[A-HJ-NP-Z2-9]{8}`, que exclui O e I (`test_rf008_compra_acima_de_299_90_gera_vale_automatico` e `test_rf008_crud_completo_do_vale`); cinco compras seguidas geraram cinco códigos diferentes (`test_rf008_codigos_dos_vales_sao_unicos`).

### Controle 4 — Validação de entrada (A03: Injection / A04)

- **Risco:** valores negativos ou gigantes, e-mails inválidos ou textos enormes gerarem vales indevidos ou quebrarem a tela.
- **Implementação:** Pydantic valida faixa do valor, `EmailStr`, tamanhos de nome e mensagem e forma de pagamento; as consultas usam parâmetros do SQLAlchemy; o banco reforça com `CHECK (valor >= 25 AND valor <= 1000)`, `CHECK (saldo >= 0 AND saldo <= valor)` e `CHECK` de status. O vale automático de R$ 149,90 está dentro da faixa permitida.
- **Teste:** valor 10 e e-mail `email-invalido` retornaram 422 pela API (`test_rf008_validacoes_e_isolamento`). No PostgreSQL (script DDL executado no PGlite), um `INSERT` direto com valor 10 foi barrado pela restrição `ck_vales_presente_valor`.

### Controle 5 — Prevenção de XSS (A03: Injection)

- **Risco:** nome ou mensagem do destinatário com HTML/JavaScript executarem código na tela do comprador.
- **Implementação:** `vale-compras.js` monta os cartões com `createElement` e `textContent`; nenhum dado da API passa por `innerHTML`. A mensagem do checkout é um `alert` de texto puro.
- **Teste:** compramos um vale com nome `<img src=x onerror=alert(1)>` e mensagem `<script>alert(2)</script>`. A lista mostrou os textos literalmente, nenhum alerta apareceu e a contagem de elementos `img`/`script` dentro da lista foi 0.

### Controle 6 — Regra de estado no servidor (A04: Insecure Design)

- **Risco:** cancelar um vale já usado (ou o pedido que o gerou) para receber estorno de um valor já consumido.
- **Implementação:** antes de alterar ou excluir, o servidor confere `status == 'ATIVO'` e `saldo == valor`; ao cancelar um pedido, recusa (400) se o vale gerado por ele já foi usado e, caso contrário, exclui o vale junto. A tela esconde os botões, mas a regra vale mesmo para chamadas diretas à API.
- **Teste:** com o saldo de um vale ajustado para R$ 50,00 de R$ 150,00, `PUT` e `DELETE` retornaram 400 "Este vale já foi utilizado…" (`test_rf008_validacoes_e_isolamento`). Com o saldo do vale automático em R$ 100,00, `DELETE /api/pedidos/{id}` retornou 400 e o vale continuou no banco (`test_rf008_pedido_com_vale_ja_usado_nao_pode_ser_cancelado`); com o vale intacto, o cancelamento retornou 204 e o vale sumiu (`test_rf008_cancelar_pedido_cancela_o_vale_gerado`).
