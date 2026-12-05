# RF-006 — Carrinho de Compras e Checkout

## Integrantes

- Carolina Gentil Cavalcante de Lima — carolina57935596@edu.df.senac.br
- Clara Gentil Cavalcante de Lima — clara57935706@edu.df.senac.br
- Maria Jeovana Silva Sales — maria59011916@edu.df.senac.br
- Matheus David Borges Soares — matheus57132436@edu.df.senac.br

---

## 1. Identificação

- **ID:** RF-006
- **Título:** Carrinho de compras e finalização do pedido (checkout)
- **Sistema:** WeBlue — loja virtual de beleza e cuidados pessoais
- **Prioridade:** Alta
- **Complexidade:** 8 story points

### a) URL da aplicação (deploy online)

- **Carrinho:** https://weblue-rho.vercel.app/carrinho
- **Checkout:** https://weblue-rho.vercel.app/checkout
- **Meus pedidos:** https://weblue-rho.vercel.app/pedidos
- **Documentação interativa da API:** https://weblue-rho.vercel.app/docs
- **Plataforma:** Vercel (região `gru1`, São Paulo)
- **Acesso:** público. Para finalizar a compra é preciso criar uma conta em https://weblue-rho.vercel.app/cadastro e entrar.

### b) Banco de dados online

- **BD:** PostgreSQL no Neon (projeto "WeBlue SITE", região AWS São Paulo)
- **Link:** ⚠️ PREENCHER com o link do projeto no console do Neon
- **Acesso:** leitura para o professor (prof.edilberto.silva@gmail.com)
- **Tabelas principais:** `pedidos` e `itens_pedido` (com chaves estrangeiras para `clientes` e `produtos`)

### c) Repositório GitHub

- **Repositório:** https://github.com/gentilclara65-hub/WeBlue
- **Branch principal:** `main`
- **Arquivos deste RF:**
  - Interface: `src/frontend/carrinho.html`, `src/frontend/checkout.html`, `src/frontend/pedidos.html`
  - Código da interface: `src/frontend/js/carrinho.js`, `src/frontend/js/checkout.js`, `src/frontend/js/pedidos.js`
  - API: `src/backend/app/routers/pedidos.py` e `src/backend/app/schemas/pedido.py`
  - Modelos: `src/backend/app/models/pedido.py` e `src/backend/app/models/item_pedido.py`
  - Estrutura do banco: migrações `src/backend/migrations/versions/001_baseline.py` e `004_pedido_cupom.py`
  - Testes: `src/backend/tests/test_sales_flow.py`

---

## 2. Descrição e Atores

### 2.1 Descrição

O RF-006 cobre o caminho entre escolher um produto e concluir a compra. Na vitrine, o cliente adiciona produtos ao carrinho. O carrinho fica salvo no próprio navegador (`localStorage`), por isso continua lá mesmo se a página for recarregada ou fechada, e não exige login para ser montado.

Na página do carrinho o cliente vê cada produto com imagem, preço e subtotal, aumenta ou diminui a quantidade, remove itens, aplica um cupom de desconto (RF-007) e escolhe PIX ou cartão. O resumo ao lado mostra quantidade de itens, subtotal, desconto e total, atualizados a cada mudança.

No checkout, já autenticado, o cliente informa o endereço de entrega, a forma de pagamento e, no cartão, o número de parcelas (1 a 6, sem juros). Ao confirmar, a API busca no banco o preço atual de cada produto, confere o estoque, recalcula o cupom, simula o pagamento, baixa o estoque e grava o pedido e seus itens em uma única transação. O pedido criado aparece na página **Meus pedidos**, e o administrador acompanha os pedidos, o estoque e os relatórios de vendas pelo painel.

### 2.2 Benefícios para o negócio

- Transforma a visita em venda, com um fluxo curto entre o carrinho e a confirmação.
- Evita vender o que não existe: o estoque é conferido e baixado na mesma transação do pedido.
- Protege o faturamento: o preço e o desconto são sempre recalculados pelo servidor.
- Dá histórico ao cliente e dados ao administrador (pedidos, estoque e produtos mais vendidos).
- O carrinho salvo no navegador não se perde se o cliente fechar a página antes de comprar.

### 2.3 Atores

#### Visitante

- **Papel:** montar o carrinho antes de entrar na conta.
- **Permissões:** Create, Read, Update e Delete **dos itens do carrinho** (no próprio navegador).
- **Acesso:** `/carrinho`. Ao tentar finalizar, é levado ao login.

#### Cliente autenticado

- **Papel:** finalizar a compra e consultar os próprios pedidos.
- **Permissões:** Create (pedido) e Read (somente os próprios pedidos), além do CRUD do carrinho.
- **Acesso:** `/carrinho`, `/checkout` e `/pedidos`.

#### Administrador

- **Papel:** acompanhar vendas e estoque.
- **Permissões:** Read de todos os pedidos, do estoque e dos relatórios.
- **Acesso:** painel administrativo (`/admin-produtos`).

#### Sistema WeBlue

- **Papel:** validar dados, calcular valores, simular o pagamento, baixar estoque e gravar o pedido.

### 2.4 Matriz de permissões CRUD

| Operação | Onde acontece | Visitante | Cliente | Administrador |
|---|---|:---:|:---:|:---:|
| Create — adicionar item ao carrinho | Navegador (`localStorage`) | ✅ | ✅ | — |
| Create — finalizar pedido | `POST /api/pedidos/checkout` | ❌ (401) | ✅ | — |
| Read — ver carrinho e resumo | Navegador | ✅ | ✅ | — |
| Read — meus pedidos | `GET /api/pedidos/me` | ❌ (401) | ✅ só os seus | — |
| Read — todos os pedidos, estoque e relatórios | `GET /api/pedidos`, `/estoque`, `/relatorios/*` | ❌ | ❌ (401) | ✅ |
| Update — alterar quantidade de um item | Navegador | ✅ | ✅ | — |
| Delete — remover item do carrinho | Navegador | ✅ | ✅ | — |

### 2.5 Validações

- Cada item precisa de `produto_id` e `quantidade` maiores que zero; a lista não pode estar vazia.
- Produto inexistente ou inativo é recusado.
- A quantidade não pode passar do estoque disponível.
- Endereço obrigatório, entre 5 e 250 caracteres.
- Forma de pagamento `PIX` ou `CARTAO`; PIX só à vista; cartão de 1 a 6 parcelas.
- Cupom, quando informado, é validado de novo no servidor (RF-007).

---

## 3. Casos de Uso, Regras de Negócio e Requisitos Não Funcionais

### UC-006 — Comprar produtos pelo carrinho

**Pré-condições**

- Existe ao menos um produto ativo com estoque.
- Para finalizar: cliente com conta ativa e autenticado.

**Fluxo principal**

1. O cliente clica em **Adicionar ao carrinho** em um produto da vitrine; o contador do carrinho no topo aumenta.
2. Abre **Meu carrinho**; a lista mostra imagem, nome, preço unitário, quantidade e subtotal de cada item.
3. Usa os botões **+** e **−** para ajustar a quantidade; o resumo é recalculado na hora.
4. (Opcional) Digita um cupom e clica em **Aplicar**; o desconto aparece no resumo (RF-007).
5. Escolhe PIX ou cartão e clica em **Continuar para o checkout**.
6. Se não estiver logado, é levado ao login e volta para o checkout depois de entrar.
7. No checkout, preenche o endereço, confirma a forma de pagamento e, no cartão, escolhe as parcelas.
8. Clica em **Finalizar pedido**.
9. A API valida o token e os dados, busca os preços no banco, confere o estoque e recalcula o cupom.
10. O pagamento é simulado, o estoque é baixado e o pedido é gravado como `PAGO` com seus itens.
11. A tela mostra "Compra realizada com sucesso! Pedido nº N" e o carrinho é esvaziado.
12. O pedido passa a aparecer em **Meus pedidos**.

**Pós-condições**

- Pedido gravado em `pedidos` e itens em `itens_pedido`, com data e hora registradas pelo banco.
- Estoque de cada produto reduzido na quantidade comprada.
- Cupom e desconto aplicados guardados no pedido.

**Fluxos alternativos**

- **FA-01 — Carrinho vazio:** a página mostra "Seu carrinho está vazio. Adicione produtos para continuar." e o checkout não é liberado.
- **FA-02 — Cliente não autenticado:** a API responde 401 "Autenticação necessária." e a tela leva ao login.
- **FA-03 — Estoque insuficiente:** 400 "Produto '...' não possui estoque suficiente. Disponível: N".
- **FA-04 — Estoque mudou durante a compra:** outro cliente comprou antes; 409 "O estoque de '...' foi alterado. Atualize o carrinho e tente novamente."
- **FA-05 — Produto inativo ou inexistente:** 404 "Produto N não encontrado ou indisponível."
- **FA-06 — Dados inválidos:** endereço curto, forma de pagamento desconhecida ou PIX parcelado são recusados com 422 e a mensagem do campo.
- **FA-07 — Cupom inválido ou abaixo do mínimo:** 400 com a mensagem do cupom; o pedido não é criado.
- **FA-08 — Sessão expirada:** 401 "Token inválido ou expirado."; o token é descartado e o cliente volta ao login.

### Regras de negócio

- **RN-01:** O preço de cada item vem sempre do banco no momento do checkout, nunca do navegador.
- **RN-02:** Só produtos com status `ATIVO` podem ser vendidos.
- **RN-03:** A venda não pode deixar o estoque negativo; a baixa só acontece se houver saldo.
- **RN-04:** Pedido, itens e baixa de estoque são gravados juntos; se algo falhar, nada é gravado.
- **RN-05:** PIX é sempre à vista; cartão aceita de 1 a 6 parcelas sem juros.
- **RN-06:** Itens repetidos do mesmo produto são somados em uma única linha.
- **RN-07:** O cliente só vê os próprios pedidos.
- **RN-08:** O pagamento é simulado; nenhum dado de cartão é gravado.

### Requisitos não funcionais

- **RNF-01:** Interface responsiva em 320 px, 768 px e 1024 px ou mais.
- **RNF-02:** Finalização do pedido em menos de 2 segundos.
- **RNF-03:** Compatível com Chrome, Firefox, Safari e Edge.
- **RNF-04:** Consistência do estoque com bloqueio das linhas de produto durante a transação.
- **RNF-05:** Mensagens em português e estados de tela de carregando, erro, vazio e sucesso.

---

## 4. Protótipo Funcional

| Operação | Ação na interface | Onde | Resposta |
|---|---|---|---|
| Create | **Adicionar ao carrinho** na vitrine | Navegador | item salvo no `localStorage` |
| Create | **Finalizar pedido** no checkout | `POST /api/pedidos/checkout` | `200` / `400` / `401` / `404` / `409` / `422` |
| Read | Abrir **Meu carrinho** | Navegador | lista e resumo |
| Read | Abrir **Meus pedidos** | `GET /api/pedidos/me` | `200` / `401` |
| Read (admin) | Painel: pedidos, estoque e relatórios | `GET /api/pedidos`, `/api/pedidos/estoque`, `/api/pedidos/relatorios/vendas`, `/api/pedidos/relatorios/produtos` | `200` / `401` |
| Update | Botões **+** e **−** do item | Navegador | quantidade e totais atualizados |
| Delete | Botão **Remover** do item | Navegador | item sai da lista |

- **Documentação da API:** as rotas acima estão na documentação interativa gerada pelo FastAPI em https://weblue-rho.vercel.app/docs e em `docs/api/openapi.json`.
- **Estados de tela:** vazio (carrinho sem itens), carregando (botão muda para "Processando compra..." e fica desativado), erro (mensagem em vermelho), sucesso ("Compra realizada com sucesso! Pedido nº N") e preenchido (lista de itens).

**Limitação conhecida:** depois de finalizado, o pedido não pode ser alterado nem cancelado pelo cliente; a alteração e a exclusão existem apenas nos itens do carrinho, antes da compra.

---

## 5. Arquitetura e Decisões

### 5.1 Diagrama de arquitetura

```mermaid
flowchart LR
    subgraph Navegador["Navegador do cliente"]
        C[carrinho.html + carrinho.js]
        K[checkout.html + checkout.js]
        P[pedidos.html + pedidos.js]
        LS[(localStorage<br/>carrinho, cupom,<br/>pagamento)]
        C <--> LS
        K <--> LS
    end

    subgraph Vercel["Vercel — FastAPI (Python)"]
        R[routers/pedidos.py]
        S[schemas/pedido.py<br/>validação Pydantic]
        A[Autenticação JWT]
        CP[services/cupons.py]
        PG[simular_pagamento]
    end

    DB[(Neon PostgreSQL<br/>produtos · pedidos · itens_pedido)]

    K -- "POST /api/pedidos/checkout (Bearer)" --> R
    P -- "GET /api/pedidos/me (Bearer)" --> R
    C -- "POST /api/cupons/validar" --> CP
    R --> S
    R --> A
    R --> CP
    R --> PG
    R -- "SQLAlchemy (transação)" --> DB
```

### 5.2 Fluxo de dados do checkout

```mermaid
sequenceDiagram
    actor Cliente
    participant UI as checkout.js
    participant API as FastAPI
    participant BD as Neon

    Cliente->>UI: preenche endereço e pagamento e clica em Finalizar
    UI->>API: POST /api/pedidos/checkout + token JWT<br/>(itens: produto_id e quantidade)
    API->>API: valida token e corpo (Pydantic)
    API->>BD: SELECT produtos ... FOR UPDATE
    BD-->>API: preços e estoque atuais
    API->>API: calcula subtotal, cupom, total e parcelas
    API->>API: simula pagamento
    API->>BD: UPDATE estoque (só se houver saldo)
    API->>BD: INSERT pedido e itens
    API->>BD: COMMIT
    API-->>UI: 200 {pedido}
    UI-->>Cliente: confirmação e carrinho vazio
```

### 5.3 Padrão de projeto

Arquitetura em camadas (MVC adaptado a uma API REST): os **modelos** SQLAlchemy representam as tabelas, as **rotas** FastAPI fazem o papel de controlador e os **schemas** Pydantic definem o contrato de entrada. A interface em HTML, CSS e JavaScript é a camada de apresentação e só conversa com a API por HTTP. A divisão permite testar a regra de negócio sem a interface, como fazem os testes de `test_sales_flow.py`.

### 5.4 Decisões de arquitetura (ADRs)

- **ADR-001 — FastAPI com SQLAlchemy.** Validação automática das entradas, documentação OpenAPI gerada pelo próprio framework e suporte a transações com bloqueio de linha.
- **ADR-002 — Carrinho no `localStorage`.** O visitante monta o carrinho sem conta e sem chamadas ao servidor; o banco só recebe dados quando a compra é confirmada.
- **ADR-003 — Preço sempre recalculado no servidor.** O navegador envia apenas `produto_id` e `quantidade`; assim, um preço alterado no navegador não muda o valor cobrado.
- **ADR-004 — Transação única com `SELECT ... FOR UPDATE`.** Pedido, itens e estoque são gravados juntos e duas compras simultâneas não vendem a mesma unidade.
- **ADR-005 — Pagamento simulado.** O projeto é acadêmico; a função `simular_pagamento` aceita PIX e cartão sem coletar dados reais, e pode ser trocada por um provedor de pagamento no futuro.
- **ADR-006 — Neon e Vercel.** PostgreSQL gerenciado e gratuito, deploy automático a cada push na `main` e servidor em São Paulo, perto dos usuários.

---

## 6. Segurança (OWASP Top 10)

### Controle 1 — Integridade do preço (A04: Insecure Design)

- **Risco:** o cliente alterar o preço ou o total no navegador e pagar menos.
- **Implementação:** a API aceita só `produto_id` e `quantidade` de cada item. Preço, subtotal, desconto e total são calculados no servidor com os valores do banco; campos extras no corpo da requisição são ignorados.
- **Teste:** enviamos ao checkout o produto de R$ 399,90 com o cupom KIT15 e acrescentamos ao corpo `"preco": 0.01`, `"preco_unitario": 0.01`, `"valor_total": 1` e `"desconto": 399`. O pedido foi gravado com total de R$ 364,90 e desconto de R$ 35,00, os valores corretos; os campos falsos não tiveram efeito.

### Controle 2 — Autenticação e controle de acesso (A01: Broken Access Control / A07)

- **Risco:** alguém finalizar compras sem conta, ver pedidos de outro cliente ou acessar os relatórios do administrador.
- **Implementação:** checkout e "meus pedidos" exigem um token JWT de cliente válido; o id do cliente vem do token, nunca do corpo. As rotas de pedidos gerais, estoque e relatórios exigem token de administrador.
- **Teste:** no site publicado, `POST /api/pedidos/checkout` sem token respondeu 401 "Autenticação necessária." e com token forjado respondeu 401 "Token inválido ou expirado."; `GET /api/pedidos/me`, `/api/pedidos` e `/api/pedidos/estoque` sem token responderam 401. Em teste local, o cliente A comprou e viu 1 pedido, enquanto o cliente B viu 0; o token de cliente nas rotas de administrador recebeu 401.

### Controle 3 — Validação de entrada e SQL Injection (A03: Injection)

- **Risco:** dados malformados ou comandos SQL no formulário corromperem o banco.
- **Implementação:** o corpo é validado com Pydantic (tipos, tamanhos, quantidade maior que zero, forma de pagamento conhecida) e todas as consultas usam o SQLAlchemy com parâmetros, sem montar SQL com texto do usuário.
- **Teste:** no site publicado, quantidade `-5` respondeu 422. Em teste local, endereço com 3 caracteres, forma de pagamento `BOLETO` e PIX em 3 parcelas responderam 422. Um endereço com `'); DROP TABLE pedidos; --` foi aceito apenas como texto: o pedido foi criado normalmente e a tabela `pedidos` continuou com todos os registros.

### Controle 4 — Prevenção de XSS (A03: Injection)

- **Risco:** um nome de produto ou dado salvo no navegador conter HTML/JavaScript que execute na página.
- **Implementação:** `carrinho.js`, `checkout.js` e `pedidos.js` montam a tela com `createElement` e `textContent`; nenhum desses arquivos usa `innerHTML`.
- **Teste:** no site publicado, gravamos no carrinho um item com o nome `<img src=x onerror="...">Kit` e um endereço com `<script>`, e recarregamos a página. O nome apareceu escrito literalmente, nenhum script rodou e não foi criado nenhum elemento `img` ou `script` com o conteúdo injetado.

### Controle 5 — Dados de pagamento e consistência do estoque (A04 / A08)

- **Risco:** guardar número de cartão no banco ou vender a mesma unidade para duas pessoas.
- **Implementação:** o número do cartão não é gravado (a tabela `pedidos` não tem coluna para ele); a baixa de estoque usa `UPDATE ... WHERE estoque >= quantidade` dentro da transação e desfaz tudo se falhar.
- **Teste:** com estoque de 8 unidades, um pedido de 50 respondeu 400 "Produto 'Kit' não possui estoque suficiente. Disponível: 8" e o estoque não mudou. As colunas da tabela `pedidos` no Neon foram conferidas e não há campo de cartão.
