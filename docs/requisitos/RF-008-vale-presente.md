# RF-008 — Vale-Compras (Vale-Presente)

## Integrantes

- Carolina Gentil Cavalcante de Lima — carolina57935596@edu.df.senac.br
- Clara Gentil Cavalcante de Lima — clara57935706@edu.df.senac.br
- Maria Jeovana Silva Sales — maria59011916@edu.df.senac.br
- Matheus David Borges Soares — matheus57132436@edu.df.senac.br

---

## 1. Identificação

- **ID:** RF-008
- **Título:** Vale-compras: campanha e catálogo de vales-presente
- **Sistema:** WeBlue — loja virtual de beleza e cuidados pessoais
- **Prioridade:** Média
- **Complexidade:** 5 story points

### a) URL da aplicação (deploy online)

- **Página da campanha:** https://weblue-rho.vercel.app/vale-compras
- **Vales à venda (categoria):** https://weblue-rho.vercel.app/categoria.html?categoria=Vale-compras
- **Gestão dos vales (administrador):** https://weblue-rho.vercel.app/admin-produtos — login em https://weblue-rho.vercel.app/admin-login
- **Credenciais de teste do administrador:** ⚠️ PREENCHER (e-mail e senha de uma conta de teste)
- **Documentação interativa da API:** https://weblue-rho.vercel.app/docs
- **Plataforma:** Vercel (região `gru1`, São Paulo)

### b) Banco de dados online

- **BD:** PostgreSQL no Neon (projeto "WeBlue SITE", região AWS São Paulo)
- **Link:** ⚠️ PREENCHER com o link do projeto no console do Neon
- **Acesso:** leitura para o professor (prof.edilberto.silva@gmail.com)
- **Tabela principal:** `produtos`, registros com `categoria = 'Vale-compras'`; a venda fica em `pedidos` e `itens_pedido` (RF-006)

### c) Repositório GitHub

- **Repositório:** https://github.com/gentilclara65-hub/WeBlue
- **Branch principal:** `main`
- **Arquivos deste RF:**
  - Página da campanha: `src/frontend/vale-compras.html` e `src/frontend/css/vale-compras.css`
  - Vitrine da categoria: `src/frontend/js/categoria.js` (tratamento da categoria "Vale-compras") e o atalho na `home.html`
  - Gestão: `src/frontend/admin-produtos.html` e `src/frontend/js/admin-produtos.js` (categoria "Vale-compras" no formulário)
  - API: `src/backend/app/routers/produtos.py` e `src/backend/app/schemas/produto.py`; rota da página em `src/backend/app/main.py`
  - Imagem do vale: `src/frontend/img/produtos/Vale-Presente WeBlue Dourado.png`
  - Documentação da API: `docs/api/swagger.json` (rotas `/api/produtos`)

---

## 2. Descrição e Atores

### 2.1 Descrição

O RF-008 trata do vale-compras da WeBlue, o vale-presente que o cliente compra para presentear alguém ou para usar depois na loja. Ele tem duas partes: a página da campanha e o catálogo de vales.

A **página da campanha** (`/vale-compras`) divulga a promoção "Seu carinho merece um presente!", que anuncia R$ 149,90 em vale-presente nas compras acima de R$ 299,90, explica as duas formas de usar o vale (como desconto em uma próxima compra ou para escolher produtos) e leva o cliente de volta às compras. Ela é acessada pelo cartão "Vale-compras" da página inicial.

O **catálogo de vales** usa a estrutura de produtos da loja. O administrador cadastra cada vale-presente (por exemplo, "Vale-Presente WeBlue Dourado" de R$ 149,90) como um produto da categoria **Vale-compras**, com valor, quantidade disponível, descrição e imagem. Os vales ativos aparecem para o cliente no botão "Vale-compras" da página inicial, com o título "Nosso benefício", e são comprados pelo mesmo carrinho e checkout dos demais produtos (RF-006). O administrador pode alterar o valor ou o estoque de um vale e desativá-lo quando a campanha acabar; o vale desativado sai da vitrine, mas continua no banco para manter o histórico dos pedidos.

### 2.2 Benefícios para o negócio

- Abre uma nova fonte de receita em datas comemorativas, com pagamento antecipado.
- Traz novos clientes: quem recebe o vale conhece a loja.
- Reaproveita o cadastro, a vitrine, o carrinho e o checkout que já existem, sem um fluxo de compra paralelo.
- A equipe liga e desliga campanhas de vale pelo painel, sem mudar código.

### 2.3 Atores

#### Visitante e cliente

- **Papel:** conhecer a campanha, ver os vales disponíveis e comprá-los.
- **Permissões:** Read da campanha e dos vales ativos; compra pelo checkout quando autenticado (RF-006).
- **Acesso:** `/vale-compras`, página inicial e categoria "Vale-compras".

#### Administrador

- **Papel:** cadastrar, consultar, alterar e desativar os vales-presente.
- **Permissões:** Create, Read, Update e Delete (desativação) dos vales.
- **Acesso:** `/admin-produtos`, após login em `/admin-login`.

#### Sistema WeBlue

- **Papel:** validar os dados, proteger as rotas de administração e mostrar só os vales ativos.

### 2.4 Matriz de permissões CRUD

| Operação | Endpoint | Visitante / cliente | Administrador |
|---|---|:---:|:---:|
| Create — cadastrar vale | `POST /api/produtos` | ❌ (401) | ✅ |
| Read — vales ativos na vitrine | `GET /api/produtos/catalogo` e `/catalogo/{id}` | ✅ | ✅ |
| Read — todos os vales, inclusive inativos | `GET /api/produtos` e `/api/produtos/{id}` | ❌ (401) | ✅ |
| Update — alterar valor, estoque, texto ou imagem | `PUT /api/produtos/{id}` | ❌ (401) | ✅ |
| Delete — desativar vale | `DELETE /api/produtos/{id}` | ❌ (401) | ✅ |
| Comprar vale | `POST /api/pedidos/checkout` | ✅ (logado) | — |

### 2.5 Validações

- Nome de 2 a 150 caracteres; descrição com no mínimo 5.
- Valor maior que zero, com até 2 casas decimais.
- Estoque inteiro, zero ou maior.
- Categoria (2 a 100 caracteres) e marca (2 a 100) obrigatórias.
- Endereço da imagem com até 500 caracteres.
- Não é possível desativar um vale que já está inativo.

---

## 3. Casos de Uso, Regras de Negócio e Requisitos Não Funcionais

### UC-008a — Administrador gerencia os vales-presente

**Pré-condições**

- Administrador com conta ativa e autenticado no painel.

**Fluxo principal**

1. O administrador entra em `/admin-login` e abre **Gerenciamento de produtos**.
2. Clica em **+ Novo produto**; o formulário "Novo produto" abre.
3. Preenche nome "Vale-Presente WeBlue Dourado", descrição, valor 149,90, estoque 50, marca WeBlue e escolhe a categoria **Vale-compras**.
4. Clica em **Salvar produto**; a API valida os dados e grava o vale (`POST` → 201 "Produto cadastrado com sucesso.").
5. O vale aparece na lista **Produtos cadastrados** (`GET /api/produtos`).
6. Para mudar o valor, clica em editar; o formulário "Editar produto" abre com os dados atuais.
7. Altera o valor e clica em **Salvar alterações** (`PUT` → 200 "Produto atualizado com sucesso.").
8. Ao fim da campanha, clica em desativar e confirma a pergunta do navegador.
9. A API muda o status para `INATIVO` (`DELETE` → 200 "Produto desativado com sucesso.") e a lista é atualizada.
10. O vale some da vitrine do cliente, mas continua no banco.

### UC-008b — Cliente compra um vale-presente

1. O cliente abre a página inicial e clica em **Vale-compras**, ou abre a página da campanha.
2. A vitrine mostra "Nosso benefício" com os vales ativos.
3. Adiciona o vale ao carrinho e finaliza a compra pelo checkout (RF-006).

**Pós-condições**

- Vale gravado na tabela `produtos` com `categoria = 'Vale-compras'`, com data de criação e de atualização.
- Alterações e desativações gravadas no banco e refletidas na vitrine ao recarregar.
- Vale vendido registrado como item do pedido (RF-006).

**Fluxos alternativos**

- **FA-01 — Sem login de administrador:** `POST`, `PUT` e `DELETE` respondem 401 e o painel volta para o login.
- **FA-02 — Dados inválidos:** valor zero ou negativo, estoque negativo ou nome curto respondem 422; o formulário mostra o erro.
- **FA-03 — Vale inexistente:** detalhar, alterar ou desativar um id que não existe responde 404.
- **FA-04 — Desativar de novo:** um vale já inativo responde 409.
- **FA-05 — Nenhum vale ativo:** a categoria mostra a vitrine vazia, e a página da campanha continua disponível.
- **FA-06 — Vale esgotado:** o checkout recusa a quantidade acima do estoque (400), como nos demais produtos.

### Regras de negócio

- **RN-01:** Todo vale-presente é um produto da categoria "Vale-compras".
- **RN-02:** Só o administrador cadastra, altera ou desativa vales.
- **RN-03:** O cliente só vê vales com status `ATIVO`.
- **RN-04:** O vale não é apagado do banco; a exclusão é uma desativação, para preservar os pedidos já feitos.
- **RN-05:** O valor do vale é o preço do produto e é sempre lido do banco no checkout.
- **RN-06:** O estoque limita quantos vales de cada tipo podem ser vendidos.
- **RN-07:** O valor precisa ser maior que zero.

### Requisitos não funcionais

- **RNF-01:** Página da campanha e vitrine responsivas; a página `/vale-compras` foi conferida em 320 px sem rolagem horizontal e tem ajuste de layout abaixo de 750 px.
- **RNF-02:** Página da campanha estática, sem chamadas à API, carregando em menos de 2 segundos.
- **RNF-03:** Compatível com Chrome, Firefox, Safari e Edge.
- **RNF-04:** Imagem do vale com texto alternativo ("Vale-presente dourado WeBlue").
- **RNF-05:** Mensagens do painel em português.

---

## 4. Protótipo Funcional

| Operação | Ação na interface | Método | Endpoint | Resposta |
|---|---|---|---|---|
| Create | **+ Novo produto** → categoria Vale-compras → **Salvar produto** | `POST` | `/api/produtos` | `201` / `401` / `422` |
| Read | Lista **Produtos cadastrados** | `GET` | `/api/produtos` | `200` / `401` |
| Read (detalhe) | Editar um vale | `GET` | `/api/produtos/{id}` | `200` / `404` |
| Read (cliente) | Botão **Vale-compras** da página inicial | `GET` | `/api/produtos/catalogo` | `200` |
| Update | **Salvar alterações** | `PUT` | `/api/produtos/{id}` | `200` / `401` / `404` / `422` |
| Delete | Desativar → confirmar | `DELETE` | `/api/produtos/{id}` | `200` / `401` / `404` / `409` |

- **Documentação da API:** `docs/api/swagger.json` documenta `POST` e `GET /api/produtos` e `PUT` e `DELETE /api/produtos/{produto_id}`; a documentação interativa completa está em https://weblue-rho.vercel.app/docs.
- **Estados de tela:** página da campanha sempre preenchida; no painel, formulário com erro, lista atualizada após salvar e confirmação antes de desativar.

**Observações:**

- Para a demonstração, é preciso haver ao menos um vale cadastrado e ativo na categoria Vale-compras.
- A promoção "R$ 149,90 em vale-presente nas compras acima de R$ 299,90" é divulgada na página da campanha, mas ainda não é concedida automaticamente pelo checkout.

---

## 5. Arquitetura e Decisões

### 5.1 Diagrama de arquitetura

```mermaid
flowchart LR
    subgraph Navegador
        VC[vale-compras.html<br/>página da campanha]
        CAT[home.html + categoria.js<br/>vitrine Vale-compras]
        ADM[admin-produtos.html<br/>admin-produtos.js]
        CAR[carrinho e checkout<br/>RF-006]
    end

    subgraph Vercel["Vercel — FastAPI (Python)"]
        PG[main.py<br/>serve /vale-compras]
        RP[routers/produtos.py]
        AU[JWT do administrador]
        RC[routers/pedidos.py]
    end

    DB[(Neon PostgreSQL<br/>produtos · pedidos · itens_pedido)]

    VC -. "GET /vale-compras" .-> PG
    CAT -- "GET /api/produtos/catalogo" --> RP
    ADM -- "POST/GET/PUT/DELETE /api/produtos (Bearer admin)" --> RP
    RP --> AU
    CAR -- "POST /api/pedidos/checkout" --> RC
    RP -- SQLAlchemy --> DB
    RC -- SQLAlchemy --> DB
```

### 5.2 Fluxo de dados (cadastro de um vale)

```mermaid
sequenceDiagram
    actor Admin as Administrador
    participant UI as admin-produtos.js
    participant API as FastAPI
    participant BD as Neon

    Admin->>UI: preenche o vale (categoria Vale-compras) e salva
    UI->>API: POST /api/produtos + token de administrador
    API->>API: valida token e dados (Pydantic)
    API->>BD: INSERT INTO produtos
    BD-->>API: id do vale
    API-->>UI: 201 "Produto cadastrado com sucesso."
    UI->>API: GET /api/produtos
    API-->>UI: 200 lista atualizada
    Note over UI,BD: O cliente passa a ver o vale em GET /api/produtos/catalogo
```

### 5.3 Padrão de projeto

Camadas (MVC adaptado a API REST): modelo `Produto` no SQLAlchemy, rotas FastAPI como controlador, schemas Pydantic como contrato e páginas HTML/JavaScript como apresentação. O vale-presente é tratado como uma **especialização por categoria** do produto, e não como uma entidade nova, para reaproveitar a vitrine, o carrinho e o checkout.

### 5.4 Decisões de arquitetura (ADRs)

- **ADR-001 — Vale como produto da categoria "Vale-compras".** Reaproveita o CRUD de produtos, a vitrine, o carrinho e o checkout já testados, sem tabelas e telas duplicadas.
- **ADR-002 — Página da campanha estática.** O conteúdo de divulgação muda pouco; HTML e CSS puros carregam rápido e não dependem do banco.
- **ADR-003 — Exclusão por desativação.** Pedidos antigos continuam apontando para o vale vendido; apagar o registro quebraria o histórico.
- **ADR-004 — Gestão restrita ao administrador com JWT próprio.** O token de administrador é diferente do token de cliente, então um cliente logado não consegue alterar vales.
- **ADR-005 — Neon e Vercel.** Mesmo banco e mesmo deploy do restante da loja, com publicação automática a cada push na `main`.

---

## 6. Segurança (OWASP Top 10)

### Controle 1 — Gestão restrita ao administrador (A01: Broken Access Control)

- **Risco:** um visitante ou cliente criar vales, mudar o valor ou desativá-los.
- **Implementação:** `POST`, `PUT` e `DELETE /api/produtos` exigem um token JWT de administrador; o token de cliente não é aceito nessas rotas.
- **Teste:** em teste local com o código da `main`, sem token e com token de cliente, as três operações responderam 401; com token de administrador, o vale foi criado (201), alterado (200) e desativado (200).

### Controle 2 — Validação de entrada (A03: Injection / A04: Insecure Design)

- **Risco:** cadastrar um vale com valor zero ou negativo, ou estoque negativo, gerando vendas indevidas.
- **Implementação:** o schema `CriarProdutoRequest` exige valor maior que zero com até 2 casas, estoque zero ou maior e tamanhos mínimos e máximos para os textos; as gravações usam o SQLAlchemy com parâmetros.
- **Teste:** em teste local, cadastrar o vale com valor 0 respondeu 422 e com estoque -1 respondeu 422; nada foi gravado.

### Controle 3 — Valor do vale lido do banco (A04: Insecure Design)

- **Risco:** o cliente alterar no navegador o valor do vale que está comprando.
- **Implementação:** o checkout recebe só o id e a quantidade e busca o preço no banco (ver RF-006).
- **Teste:** no checkout, um item enviado com `"preco": 0.01` foi cobrado pelo preço do banco; o campo falso foi ignorado.

### Controle 4 — Vale desativado não volta a ser vendido (A01 / A04)

- **Risco:** um vale de campanha encerrada continuar disponível por link direto.
- **Implementação:** a vitrine e o detalhe público só mostram produtos `ATIVO`, e o checkout recusa produtos inativos.
- **Teste:** em teste local, depois de desativar o vale, o detalhe público `GET /api/produtos/catalogo/{id}` respondeu 404 e uma segunda desativação respondeu 409. No site publicado, um produto inativo enviado ao checkout de cupons respondeu 400 "não está disponível".

### Controle 5 — Prevenção de XSS (A03: Injection)

- **Risco:** um nome ou descrição de vale com HTML/JavaScript executar na vitrine ou no carrinho.
- **Implementação:** `admin-produtos.js` não usa `innerHTML`; `categoria.js` usa `innerHTML` só para limpar listas (`""`), e o carrinho monta os itens com `textContent`.
- **Teste:** no site publicado, um item com nome `<img src=x onerror=...>` foi colocado no carrinho; o nome apareceu como texto e nenhum script rodou.
