# RF-006 — Carrinho e Checkout (Pedidos)

## Integrantes

- Carolina Gentil Cavalcante de Lima — carolina57935596@edu.df.senac.br
- Clara Gentil Cavalcante de Lima — clara57935706@edu.df.senac.br
- Maria Jeovana Silva Sales — maria59011916@edu.df.senac.br
- Matheus David Borges Soares — matheus57132436@edu.df.senac.br

---

## 1. Identificação

- **ID:** RF-006
- **Título:** Carrinho, checkout e gestão de pedidos do cliente
- **Tipo:** Requisito funcional
- **Prioridade:** Alta
- **Complexidade:** 8 story points
- **Última atualização:** 04/12/2026

### a) URL da aplicação (deploy online)

- **Deploy:** https://weblue-rho.vercel.app
- **Telas deste RF:** https://weblue-rho.vercel.app/carrinho · https://weblue-rho.vercel.app/checkout · https://weblue-rho.vercel.app/pedidos
- **Plataforma:** Vercel (região `gru1`, São Paulo)
- **Acesso:** público. Para testar, crie uma conta em https://weblue-rho.vercel.app/cadastro e faça login.

### b) Banco de dados online

- **BD:** PostgreSQL no Neon
- **Link:** ⚠️ PREENCHER com o link do projeto no console do Neon (`https://console.neon.tech/app/projects/<id-do-projeto>`)
- **Acesso:** leitura para o professor (prof.edilberto.silva@gmail.com)
- **Tabelas principais:** `pedidos`, `itens_pedido` (dependem de `clientes` e `produtos`)

### c) Repositório GitHub

- **Repositório:** https://github.com/gentilclara65-hub/WeBlue
- **Branch principal:** `main`
- **Arquivos deste RF:**
  - Backend: `src/backend/app/routers/pedidos.py`, `src/backend/app/schemas/pedido.py`, `src/backend/app/models/pedido.py`
  - Frontend: `src/frontend/carrinho.html`, `src/frontend/checkout.html`, `src/frontend/pedidos.html`, `src/frontend/js/pedidos.js`
  - Banco: `database/rf-006-carrinho-checkout-ddl.sql` e migração `src/backend/migrations/versions/006_vales_endereco.py`
  - API: `docs/api/swagger.json` (tag **RF-006 Pedidos**)
  - Testes: `src/backend/tests/test_sales_flow.py`, `src/backend/tests/test_rf006_rf007_rf008.py`

---

## 2. Descrição e Atores

### 2.1 Descrição

O RF-006 cobre o caminho da compra na WeBlue: o cliente monta o carrinho com os produtos da vitrine, informa o endereço de entrega, escolhe PIX ou cartão (até 6 parcelas sem juros), aplica um cupom de desconto opcional e finaliza a compra. O resultado é um **pedido** gravado no banco com os itens, os valores e o endereço.

Na finalização, o servidor não confia nos preços enviados pelo navegador. Ele busca cada produto no banco, confere se está ativo e se há estoque, recalcula subtotal, desconto e total, simula o pagamento e só então baixa o estoque e grava o pedido. Tudo acontece numa única transação: se qualquer etapa falhar, nada é gravado e o estoque não muda.

Depois da compra, o cliente acompanha seus pedidos na tela **Meus pedidos**. Enquanto o pedido ainda não saiu para separação (status `PENDENTE` ou `PAGO`), ele pode **corrigir o endereço de entrega** ou **cancelar o pedido**; no cancelamento os produtos voltam ao estoque e o registro é excluído. O administrador consulta todos os pedidos, o estoque e os relatórios de vendas.

### 2.2 Benefícios para o negócio

- Venda online com preço, desconto e estoque calculados no servidor, sem risco de manipulação no navegador.
- Estoque sempre correto: baixa atômica na compra e devolução automática no cancelamento.
- Menos chamados ao atendimento: o próprio cliente corrige o endereço ou cancela antes do envio.
- Histórico de pedidos por cliente, base para relatórios de faturamento e ticket médio.
- Parcelamento e cupons aumentam a conversão do carrinho.

### 2.3 Atores

#### Cliente (autenticado)

- **Papel:** comprar, acompanhar, corrigir o endereço e cancelar os próprios pedidos.
- **Permissões:** Create, Read, Update, Delete — **somente nos próprios pedidos**.
- **Acesso:** `/carrinho`, `/checkout`, `/pedidos`.

#### Administrador

- **Papel:** acompanhar vendas e estoque.
- **Permissões:** Read em todos os pedidos, estoque e relatórios.
- **Acesso:** `/admin-dashboard` (rotas `/api/pedidos`, `/api/pedidos/estoque`, `/api/pedidos/relatorios/*`).

#### Visitante (não autenticado)

- **Papel:** montar o carrinho (guardado no navegador).
- **Permissões:** nenhuma na API de pedidos; ao finalizar, é levado ao login.

#### Sistema WeBlue

- **Papel:** validar o carrinho, recalcular valores, simular o pagamento, controlar o estoque e gravar o pedido.

### 2.4 Matriz de permissões CRUD

| Operação | Endpoint | Cliente | Administrador | Visitante |
|---|---|:---:|:---:|:---:|
| Create | `POST /api/pedidos/checkout` | ✅ | — | ❌ (401) |
| Read (meus) | `GET /api/pedidos/me` | ✅ | — | ❌ (401) |
| Read (detalhe) | `GET /api/pedidos/{id}` | ✅ só os seus (outro → 404) | — | ❌ (401) |
| Read (todos) | `GET /api/pedidos` | — | ✅ | ❌ (401) |
| Update | `PUT /api/pedidos/{id}` | ✅ só os seus, se PENDENTE/PAGO | — | ❌ (401) |
| Delete | `DELETE /api/pedidos/{id}` | ✅ só os seus, se PENDENTE/PAGO | — | ❌ (401) |

### 2.5 Validações

- Endereço obrigatório, de 5 a 250 caracteres (espaços repetidos são removidos).
- Carrinho com pelo menos 1 item; cada item com `produto_id` e `quantidade` maiores que zero.
- Produto precisa existir, estar `ATIVO` e ter estoque para a quantidade pedida (itens repetidos são somados).
- Forma de pagamento `PIX` ou `CARTAO`; PIX só à vista; cartão de 1 a 6 parcelas.
- Cupom, se informado, precisa existir, estar ativo e respeitar a compra mínima (RF-007).
- Alteração e cancelamento só para pedidos `PENDENTE` ou `PAGO`.

---

## 3. Casos de Uso, Regras de Negócio e Requisitos Não Funcionais

### UC-006 — Finalizar compra e gerenciar pedido

**Pré-condições**

- Cliente com conta ativa e autenticado (token JWT válido).
- Ao menos um produto ativo com estoque no carrinho.

**Fluxo principal — Finalizar compra (Create)**

1. O cliente adiciona produtos ao carrinho pela vitrine.
2. Em `/carrinho`, confere quantidades e clica em **Finalizar compra**.
3. Em `/checkout`, informa o endereço de entrega.
4. Escolhe PIX ou cartão e, no cartão, o número de parcelas.
5. Opcionalmente digita um cupom e clica em **Aplicar**; o sistema mostra o desconto (`POST /api/cupons/validar`).
6. Clica em **Confirmar pedido**; a tela mostra o estado *carregando*.
7. O sistema valida o token, bloqueia as linhas dos produtos (`SELECT ... FOR UPDATE`) e confere status e estoque.
8. O sistema recalcula subtotal, desconto e total com os preços do banco e calcula as parcelas.
9. O sistema simula o pagamento, baixa o estoque e grava o pedido e os itens na mesma transação.
10. A API responde **201 Created**; a tela mostra o resumo e esvazia o carrinho.

**Fluxo principal — Gerenciar pedido (Read, Update, Delete)**

1. O cliente abre **Meus pedidos** (`GET /api/pedidos/me`).
2. Clica em **Editar endereço**, corrige o campo (borda verde quando válido) e clica em **Salvar endereço** (`PUT /api/pedidos/{id}` → 200).
3. Ou clica em **Cancelar pedido** e confirma (`DELETE /api/pedidos/{id}` → 204); o pedido some da lista e o estoque volta.

**Pós-condições**

- Pedido gravado em `pedidos` com itens em `itens_pedido`, status `PAGO`, endereço, valores, cupom e parcelas.
- Estoque dos produtos reduzido na compra e restaurado no cancelamento.
- Se o total pago for maior que R$ 299,90, um vale-presente de R$ 149,90 é gravado na mesma transação e devolvido em `pedido.vale_gerado` (RF-008).
- Data e hora de criação registradas pelo banco.

**Fluxos alternativos**

- **FA-01 — Não autenticado:** a API responde 401; a tela guarda a página de retorno e leva ao login.
- **FA-02 — Estoque insuficiente:** 400 com "Produto 'X' não possui estoque suficiente. Disponível: N"; nada é gravado.
- **FA-03 — Estoque mudou durante a compra:** 409; a transação é desfeita e o cliente atualiza o carrinho.
- **FA-04 — Cupom inválido ou abaixo do mínimo:** 400 com a mensagem do cupom; o cliente remove ou troca o cupom.
- **FA-05 — PIX parcelado ou parcelas fora de 1 a 6:** 400 ou 422 com mensagem em português.
- **FA-06 — Endereço inválido na edição:** a tela mostra a borda vermelha e "O endereço precisa ter pelo menos 5 caracteres."; a API rejeitaria com 422.
- **FA-07 — Pedido já enviado:** editar ou cancelar responde 400 "Este pedido já está em separação ou foi enviado…"; os botões nem aparecem para esses pedidos.
- **FA-08 — Pedido de outro cliente:** GET, PUT ou DELETE responde 404 "Pedido não encontrado.", sem revelar que o pedido existe.

### Exemplo

Cliente compra 2 × Sérum Vitamina C (R$ 129,90) com o cupom `INAUGURA10` (10 %, máximo R$ 25,00, mínimo R$ 100,00): subtotal R$ 259,80, desconto R$ 25,00, total **R$ 234,80** no PIX. Depois corrige o endereço para "Av. Central, 200 - Taguatinga/DF" e, por fim, cancela: o estoque do sérum volta ao valor anterior.

### Regras de negócio

- **RN-01:** Preço, desconto e total são sempre calculados no servidor com os dados do banco.
- **RN-02:** Só produtos `ATIVO` com estoque suficiente podem ser vendidos; itens repetidos são somados antes da conferência.
- **RN-03:** A baixa de estoque e a gravação do pedido acontecem na mesma transação.
- **RN-04:** PIX é sempre à vista; cartão aceita de 1 a 6 parcelas sem juros, e a soma das parcelas é exatamente o total.
- **RN-05:** O cliente só vê, altera e cancela os próprios pedidos.
- **RN-06:** O endereço só pode ser alterado e o pedido só pode ser cancelado enquanto o status for `PENDENTE` ou `PAGO`.
- **RN-07:** O cancelamento devolve ao estoque a quantidade de cada item e exclui o pedido.
- **RN-08:** O pagamento é simulado; nenhum dado de cartão é armazenado.
- **RN-09:** Compra com total pago acima de R$ 299,90 gera um vale-presente (RF-008); o cancelamento do pedido cancela esse vale, a menos que ele já tenha sido usado, caso em que o pedido não pode ser cancelado.

### Requisitos não funcionais

- **RNF-01:** Interface responsiva em 320 px, 768 px e 1024 px ou mais.
- **RNF-02:** Resposta da API em menos de 2 segundos para carrinhos de até 20 itens.
- **RNF-03:** Compatível com Chrome, Firefox, Safari e Edge atuais.
- **RNF-04:** Consistência: nenhuma venda com estoque negativo, mesmo com compras simultâneas (bloqueio de linha + `UPDATE ... WHERE estoque >= quantidade`).
- **RNF-05:** Mensagens de erro em português e estados de tela *vazio*, *carregando*, *erro* e *sucesso*.
- **RNF-06:** Comunicação somente por HTTPS (Vercel).

---

## 4. Protótipo Funcional (CRUD)

**Aplicação:** https://weblue-rho.vercel.app/pedidos (após login)

| Operação | Ação na interface | Método | Endpoint | Status |
|---|---|---|---|---|
| Create | Checkout → **Confirmar pedido** | `POST` | `/api/pedidos/checkout` | `201` |
| Read | Abrir **Meus pedidos** | `GET` | `/api/pedidos/me` | `200` |
| Read (detalhe) | — (usado pela API) | `GET` | `/api/pedidos/{id}` | `200` / `404` |
| Update | **Editar endereço** → **Salvar endereço** | `PUT` | `/api/pedidos/{id}` | `200` / `400` / `404` / `422` |
| Delete | **Cancelar pedido** → confirmar | `DELETE` | `/api/pedidos/{id}` | `204` / `400` / `404` |

- **Documentação da API (obrigatória):** `docs/api/swagger.json` (OpenAPI 3.0.3, tag *RF-006 Pedidos*) — cópia em `docs/requisitos/api/swagger.json`. A documentação interativa gerada pelo FastAPI fica em https://weblue-rho.vercel.app/docs.
- **DDL:** `database/rf-006-carrinho-checkout-ddl.sql`.
- **Estados de tela:** vazio ("Sua conta ainda não possui pedidos."), carregando ("Carregando pedidos…", botão "Salvando…"), erro (faixa vermelha + borda vermelha no campo), sucesso (faixa verde), preenchido (lista de pedidos).
- **Testes automatizados:** `test_rf006_crud_completo_do_pedido`, `test_rf006_pedido_de_outro_cliente_responde_404`, `test_rf006_pedido_enviado_nao_pode_ser_alterado`, `test_rf006_endereco_invalido_responde_422`.

---

## 5. Arquitetura e Decisões

### 5.1 Diagrama

```mermaid
flowchart LR
    subgraph Navegador
        C[carrinho.html<br/>localStorage]
        K[checkout.html<br/>checkout.js]
        P[pedidos.html<br/>pedidos.js]
    end

    subgraph Vercel["Vercel — FastAPI (index.py)"]
        R[routers/pedidos.py]
        S[schemas/pedido.py<br/>Pydantic]
        CU[services/cupons.py]
        SEC[services/security.py<br/>JWT]
    end

    DB[(Neon PostgreSQL<br/>pedidos · itens_pedido<br/>produtos · cupons)]

    C --> K
    K -- "POST /api/pedidos/checkout" --> R
    P -- "GET /me · PUT/DELETE /{id}" --> R
    R --> S
    R --> SEC
    R --> CU
    R -- "SQLAlchemy (transação)" --> DB
```

### 5.2 Fluxo de dados (checkout)

```mermaid
sequenceDiagram
    actor Cliente
    participant UI as checkout.js
    participant API as FastAPI /api/pedidos
    participant BD as Neon PostgreSQL

    Cliente->>UI: Confirmar pedido
    UI->>API: POST /checkout (Bearer JWT, itens, endereço, cupom)
    API->>API: valida token e corpo (Pydantic)
    API->>BD: SELECT produtos ... FOR UPDATE
    API->>BD: SELECT cupom
    API->>API: recalcula subtotal, desconto, parcelas
    API->>BD: UPDATE produtos SET estoque = estoque - qtd
    API->>BD: INSERT pedidos, itens_pedido
    API->>BD: INSERT vales_presente (só se o total > R$ 299,90, RF-008)
    API->>BD: COMMIT
    API-->>UI: 201 Created + resumo
    UI-->>Cliente: mensagem de sucesso
```

### 5.3 Padrão de projeto

Arquitetura em camadas no estilo **MVC adaptado a API**: *Model* (SQLAlchemy em `models/`), *Controller* (routers FastAPI em `routers/`), validação/DTO (Pydantic em `schemas/`), regras reutilizáveis (`services/`) e *View* no navegador (HTML + JavaScript puro consumindo JSON). A separação facilita os testes automatizados, que trocam o banco por SQLite em memória sem mudar o código das rotas.

### 5.4 Decisões de arquitetura (ADRs)

- **ADR-001 — FastAPI + SQLAlchemy.** Validação automática com Pydantic, geração do OpenAPI e boa integração com SQLAlchemy; a equipe já usava Python.
- **ADR-002 — PostgreSQL no Neon.** Banco gerenciado gratuito, com branches para testes e suporte a `SELECT ... FOR UPDATE`, essencial para o controle de estoque.
- **ADR-003 — Preços e totais calculados no servidor.** O navegador envia apenas `produto_id` e `quantidade`; isso elimina a manipulação de preço pelo cliente.
- **ADR-004 — Cancelamento com exclusão física e devolução de estoque.** O guia exige que o registro suma da lista e do banco; a devolução de estoque na mesma transação mantém o saldo correto.
- **ADR-005 — Deploy na Vercel com `index.py`.** A mesma aplicação FastAPI serve a API e as páginas estáticas, sem CORS entre domínios e com HTTPS automático.
- **ADR-006 — Migrações com Alembic.** O esquema evolui por revisões versionadas (001 a 007), aplicadas antes do deploy.

---

## 6. Segurança (OWASP Top 10)

### Controle 1 — Controle de acesso por dono do pedido (A01: Broken Access Control / IDOR)

- **Risco:** um cliente trocar o número na URL (`/api/pedidos/43`) e ver, alterar ou cancelar o pedido de outra pessoa.
- **Implementação:** o id do cliente vem somente do token JWT, nunca do corpo da requisição. Toda rota de detalhe, alteração e exclusão busca o pedido e compara `pedido.cliente_id` com o cliente do token; se não for o dono, responde **404**, como se o pedido não existisse.
- **Teste:** criamos dois clientes, o primeiro comprou e o segundo tentou `GET`, `PUT` e `DELETE` no pedido do primeiro. As três chamadas retornaram 404 e o pedido continuou intacto. Sem token, a resposta foi 401. Automatizado em `test_rf006_pedido_de_outro_cliente_responde_404`.

### Controle 2 — Integridade de preço e estoque (A04: Insecure Design)

- **Risco:** alterar o preço no navegador (DevTools) para pagar menos, ou duas compras simultâneas venderem o mesmo último item.
- **Implementação:** o corpo do checkout não tem campo de preço. O servidor lê o preço do banco, bloqueia as linhas dos produtos durante a transação e baixa o estoque com `UPDATE ... WHERE estoque >= quantidade`; se nenhuma linha for alterada, responde 409 e desfaz tudo.
- **Teste:** enviamos direto à API um checkout com `"preco": 0.01` e `"valor_total": 0.01` extras no JSON; os campos foram ignorados e o pedido saiu com R$ 129,90, o preço do banco. Pedimos 4 unidades (duas linhas de 2) de um produto com estoque 3: resposta 400 e estoque inalterado (`test_checkout_sums_repeated_products_before_checking_stock`). Simulamos falha ao gravar um item: resposta 500 e nem o pedido nem a baixa de estoque ficaram no banco (`test_checkout_rolls_back_stock_and_order_when_item_insert_fails`).

### Controle 3 — Prevenção de SQL Injection (A03: Injection)

- **Risco:** texto malicioso no endereço ou no cupom alterar comandos SQL.
- **Implementação:** todo acesso ao banco passa pelo SQLAlchemy com parâmetros vinculados (*bound parameters*); nenhuma consulta é montada concatenando texto do usuário.
- **Teste:** editamos o endereço para `Rua A'); DROP TABLE pedidos; --`. O texto foi gravado literalmente como endereço, a tabela continuou existindo e a listagem seguiu funcionando. No cupom, `' OR '1'='1` retornou "Cupom inválido ou inexistente."

### Controle 4 — Prevenção de XSS (A03: Injection)

- **Risco:** um endereço como `<img src=x onerror=alert(1)>` executar JavaScript na tela de pedidos.
- **Implementação:** `pedidos.js` monta a tela com `document.createElement` e `textContent`; nenhum dado da API entra em `innerHTML`.
- **Teste:** salvamos o endereço `<script>alert('XSS')</script>`. A tela mostrou o texto literalmente e nenhum alerta foi executado; no DevTools, o conteúdo aparece como nó de texto, não como elemento.

### Controle 5 — Autenticação com JWT (A07: Identification and Authentication Failures)

- **Risco:** chamar a API de pedidos sem login, com token forjado ou com um token de quem já saiu da conta.
- **Implementação:** todas as rotas de pedidos exigem `Authorization: Bearer <JWT>` assinado com `JWT_SECRET_KEY`, guardada nas variáveis de ambiente da Vercel (o `.env` está no `.gitignore`). Tokens revogados no logout ficam na tabela `tokens_revogados` e passam a ser recusados.
- **Teste:** `GET /api/pedidos/me` sem token e com os 3 últimos caracteres do token trocados retornaram 401. O teste automatizado `test_revoked_access_token_is_rejected_from_another_session` confirma que um token revogado recebe 401 mesmo em outra sessão do banco.
