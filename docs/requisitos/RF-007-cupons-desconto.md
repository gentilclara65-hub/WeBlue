# RF-007 — Cupons de Desconto

## Integrantes

- Carolina Gentil Cavalcante de Lima — carolina57935596@edu.df.senac.br
- Clara Gentil Cavalcante de Lima — clara57935706@edu.df.senac.br
- Maria Jeovana Silva Sales — maria59011916@edu.df.senac.br
- Matheus David Borges Soares — matheus57132436@edu.df.senac.br

---

## 1. Identificação

- **ID:** RF-007
- **Título:** Cadastro e aplicação de cupons de desconto
- **Tipo:** Requisito funcional
- **Prioridade:** Média
- **Complexidade:** 5 story points
- **Última atualização:** 04/12/2026

### a) URL da aplicação (deploy online)

- **Deploy:** https://weblue-rho.vercel.app
- **Gestão de cupons (administrador):** https://weblue-rho.vercel.app/admin-cupons
- **Vitrine de cupons (pública):** https://weblue-rho.vercel.app/cupons
- **Aplicação no checkout:** https://weblue-rho.vercel.app/checkout
- **Plataforma:** Vercel (região `gru1`)
- **Credenciais de teste do administrador:** ⚠️ PREENCHER — e-mail e senha de uma conta de administrador criada só para a correção (login em https://weblue-rho.vercel.app/admin-login). Não use a senha de uma conta real.

### b) Banco de dados online

- **BD:** PostgreSQL no Neon
- **Link:** ⚠️ PREENCHER com o link do projeto no console do Neon (`https://console.neon.tech/app/projects/<id-do-projeto>`)
- **Acesso:** leitura para o professor (prof.edilberto.silva@gmail.com)
- **Tabela principal:** `cupons` (o código aplicado fica gravado em `pedidos.cupom_codigo`)

### c) Repositório GitHub

- **Repositório:** https://github.com/gentilclara65-hub/WeBlue
- **Branch principal:** `main`
- **Arquivos deste RF:**
  - Backend: `src/backend/app/routers/cupons.py`, `src/backend/app/services/cupons.py`, `src/backend/app/schemas/cupom.py`, `src/backend/app/models/cupom.py`
  - Frontend: `src/frontend/admin-cupons.html`, `src/frontend/js/admin-cupons.js`, `src/frontend/css/admin-cupons.css`, `src/frontend/cupons.html`, `src/frontend/js/cupons.js`
  - Banco: `database/rf-007-cupons-desconto-ddl.sql` e migração `005_cupons.py`
  - API: `docs/api/swagger.json` (tag **RF-007 Cupons**)
  - Testes: `src/backend/tests/test_rf006_rf007_rf008.py`

---

## 2. Descrição e Atores

### 2.1 Descrição

O RF-007 permite que a WeBlue crie campanhas de desconto sem mexer no código. O administrador cadastra cupons pelo painel informando um código (por exemplo `NATAL20`), o tipo de desconto (percentual ou valor fixo), o valor, a compra mínima e, no percentual, o desconto máximo em reais. Cada cupom pode ser ativado ou desativado.

Os cupons ativos aparecem na página pública `/cupons`, onde o cliente copia o código. No checkout, o cliente digita o código e o sistema valida o cupom no banco, confere a compra mínima e mostra o desconto calculado antes da confirmação. Na finalização, o desconto é recalculado no servidor e o código usado fica registrado no pedido (RF-006).

Antes desta versão, os cupons ficavam fixos em uma lista dentro do código Python; qualquer mudança exigia novo deploy. Agora eles ficam na tabela `cupons`, com os mesmos 10 cupons de lançamento cadastrados pela migração, e o administrador tem o CRUD completo.

### 2.2 Benefícios para o negócio

- Campanhas criadas, ajustadas e encerradas pelo próprio administrador, sem desenvolvedor.
- Controle de margem: compra mínima e teto de desconto por cupom.
- Desativação imediata de um cupom vazado, sem apagar o histórico.
- Rastreabilidade: cada pedido guarda o código e o valor do desconto aplicado.
- Página de cupons aumenta o engajamento e a conversão.

### 2.3 Atores

#### Administrador

- **Papel:** gerenciar os cupons.
- **Permissões:** Create, Read, Update, Delete.
- **Acesso:** `/admin-cupons` (token de administrador).

#### Cliente / visitante

- **Papel:** consultar cupons ativos e aplicá-los no carrinho.
- **Permissões:** Read (somente cupons ativos) e validação do cupom no carrinho.
- **Acesso:** `/cupons`, `/carrinho`, `/checkout`.

#### Sistema WeBlue

- **Papel:** validar regras do cupom, calcular o desconto e registrá-lo no pedido.

### 2.4 Matriz de permissões CRUD

| Operação | Endpoint | Administrador | Cliente/Visitante |
|---|---|:---:|:---:|
| Create | `POST /api/cupons` | ✅ | ❌ (401) |
| Read (ativos) | `GET /api/cupons` | ✅ | ✅ |
| Read (todos, inclusive inativos) | `GET /api/cupons?incluir_inativos=true` | ✅ | ❌ (401) |
| Read (detalhe) | `GET /api/cupons/{id}` | ✅ | ❌ (401) |
| Update | `PUT /api/cupons/{id}` | ✅ | ❌ (401) |
| Delete | `DELETE /api/cupons/{id}` | ✅ | ❌ (401) |
| Validar no carrinho | `POST /api/cupons/validar` | ✅ | ✅ |

### 2.5 Validações

- Código obrigatório, de 3 a 40 letras ou números, sem espaços; convertido para maiúsculas.
- Código único (não pode repetir).
- Tipo `percentual` ou `fixo`.
- Valor maior que zero; no percentual, no máximo 100.
- Compra mínima maior ou igual a zero.
- Desconto máximo (limite) maior que zero ou vazio; ignorado no tipo fixo.

---

## 3. Casos de Uso, Regras de Negócio e Requisitos Não Funcionais

### UC-007 — Gerenciar cupons de desconto

**Pré-condições**

- Administrador autenticado em `/admin-login`.

**Fluxo principal**

1. O administrador abre `/admin-cupons`; a tela mostra *Carregando cupons…* e lista todos os cupons (`GET /api/cupons?incluir_inativos=true`).
2. No formulário **Novo cupom**, digita o código `NATAL20`.
3. Escolhe o tipo **Percentual** e informa o valor `20`.
4. Informa compra mínima `100` e desconto máximo `50`.
5. A cada campo, a borda fica verde quando válida e vermelha com a mensagem do erro quando inválida.
6. Clica em **Cadastrar cupom**; o botão mostra *Salvando…* (`POST /api/cupons` → 201).
7. Aparece "Cupom NATAL20 cadastrado com sucesso!" e o cupom entra na tabela.
8. Para alterar, clica em **Editar**; os dados carregam no formulário (`GET /api/cupons/{id}`), ele muda o valor para 25 e salva (`PUT` → 200).
9. Para encerrar a campanha sem excluir, desmarca **Cupom ativo** e salva; o cupom some de `/cupons`.
10. Para excluir, clica em **Excluir** e confirma (`DELETE` → 204); o cupom some da tabela e do banco.

**Fluxo do cliente**

1. O cliente copia o código em `/cupons`.
2. No checkout, digita o código e clica em **Aplicar** (`POST /api/cupons/validar` → 200 com subtotal, desconto e total).
3. Ao confirmar a compra, o servidor recalcula o desconto e grava o cupom no pedido.

**Pós-condições**

- Cupom gravado, alterado ou removido na tabela `cupons`.
- Data de criação registrada automaticamente.
- Pedidos com cupom guardam `cupom_codigo`, `valor_subtotal` e `valor_desconto`.

**Fluxos alternativos**

- **FA-01 — Código repetido:** a API responde 400 "Já existe um cupom com este código."; a mensagem aparece em vermelho.
- **FA-02 — Percentual acima de 100 ou valor zero:** a tela bloqueia o envio; se enviado direto à API, 422.
- **FA-03 — Código com espaço ou símbolo:** "Use de 3 a 40 letras ou números, sem espaços."; API 422.
- **FA-04 — Cupom inexistente ou inativo no carrinho:** 400 "Cupom inválido ou inexistente."
- **FA-05 — Compra abaixo do mínimo:** 400 "Este cupom exige uma compra mínima de R$ 100.00."
- **FA-06 — Sessão de administrador expirada:** 401; a tela volta para `/admin-login`.
- **FA-07 — Cupom não encontrado ao editar ou excluir:** 404 "Cupom não encontrado."

### Exemplo

Cupom `INAUGURA10`: 10 %, compra mínima R$ 100,00, desconto máximo R$ 25,00. Carrinho de R$ 259,80 → 10 % seria R$ 25,98, limitado a **R$ 25,00**; total R$ 234,80. Cupom `MIMO20` (fixo R$ 20,00, mínimo R$ 150,00) em carrinho de R$ 129,90 → recusado por compra mínima.

### Regras de negócio

- **RN-01:** O código do cupom é único e sempre armazenado em maiúsculas.
- **RN-02:** Desconto percentual vai de 0,01 % a 100 %; desconto fixo é em reais.
- **RN-03:** O desconto percentual respeita o limite máximo em reais, quando definido.
- **RN-04:** O cupom só vale se o subtotal for maior ou igual à compra mínima.
- **RN-05:** O desconto nunca passa do subtotal (o total nunca fica negativo).
- **RN-06:** Só cupons ativos podem ser aplicados e aparecem na página pública.
- **RN-07:** Apenas o administrador cria, altera, desativa ou exclui cupons.
- **RN-08:** Excluir um cupom não altera pedidos antigos, que guardam o código como texto.

### Requisitos não funcionais

- **RNF-01:** Painel responsivo em 320 px, 768 px e 1024 px ou mais (a tabela rola na horizontal no celular).
- **RNF-02:** Validação do cupom no carrinho em menos de 1 segundo.
- **RNF-03:** Compatível com Chrome, Firefox, Safari e Edge.
- **RNF-04:** Valores monetários em `NUMERIC(10,2)` e arredondamento `ROUND_HALF_UP`.
- **RNF-05:** Mensagens de erro em português, campos com `label` e `aria-invalid` para leitores de tela.
- **RNF-06:** Regras de integridade também no banco (`UNIQUE` e `CHECK`).

---

## 4. Protótipo Funcional (CRUD)

**Aplicação:** https://weblue-rho.vercel.app/admin-cupons (login de administrador)

| Operação | Ação na interface | Método | Endpoint | Status |
|---|---|---|---|---|
| Create | Formulário → **Cadastrar cupom** | `POST` | `/api/cupons` | `201` / `400` / `422` |
| Read | Tabela ao abrir a tela | `GET` | `/api/cupons?incluir_inativos=true` | `200` |
| Read (detalhe) | **Editar** carrega o formulário | `GET` | `/api/cupons/{id}` | `200` / `404` |
| Update | **Editar** → **Salvar alterações** | `PUT` | `/api/cupons/{id}` | `200` / `400` / `404` / `422` |
| Delete | **Excluir** → confirmar | `DELETE` | `/api/cupons/{id}` | `204` / `404` |

- **Documentação da API (obrigatória):** `docs/api/swagger.json` (OpenAPI 3.0.3, tag *RF-007 Cupons*), cópia em `docs/requisitos/api/swagger.json`. Documentação interativa: https://weblue-rho.vercel.app/docs.
- **DDL:** `database/rf-007-cupons-desconto-ddl.sql` (tabela, restrições, índice e os 10 cupons iniciais).
- **Estados de tela:** vazio ("Nenhum cupom cadastrado…"), carregando ("Carregando cupons…", "Salvando…", "Excluindo…"), erro (faixa vermelha e bordas vermelhas), sucesso (faixa verde), preenchido (tabela).
- **Testes automatizados:** `test_rf007_crud_completo_do_cupom`, `test_rf007_validacoes_e_permissoes`, `test_rf007_checkout_usa_cupom_do_banco`.

---

## 5. Arquitetura e Decisões

### 5.1 Diagrama

```mermaid
flowchart LR
    subgraph Navegador
        A[admin-cupons.html<br/>admin-cupons.js]
        V[cupons.html<br/>cupons.js]
        K[checkout.js]
    end

    subgraph Vercel["Vercel — FastAPI"]
        R[routers/cupons.py]
        SC[schemas/cupom.py<br/>Pydantic]
        SV[services/cupons.py<br/>calcular_desconto]
        P[routers/pedidos.py]
        AS[services/admin_security.py<br/>JWT admin]
    end

    DB[(Neon PostgreSQL<br/>cupons · pedidos)]

    A -- "CRUD /api/cupons (Bearer admin)" --> R
    V -- "GET /api/cupons" --> R
    K -- "POST /api/cupons/validar" --> R
    K -- "POST /api/pedidos/checkout" --> P
    R --> SC
    R --> AS
    R --> SV
    P --> SV
    SV --> DB
    R --> DB
```

### 5.2 Fluxo de dados (cadastro e uso)

```mermaid
sequenceDiagram
    actor Admin
    actor Cliente
    participant API as FastAPI
    participant BD as Neon

    Admin->>API: POST /api/cupons {codigo, tipo, valor...} + Bearer admin
    API->>API: valida token e campos (Pydantic)
    API->>BD: SELECT código existente?
    API->>BD: INSERT cupons
    API-->>Admin: 201 Created
    Cliente->>API: POST /api/cupons/validar {codigo, itens}
    API->>BD: SELECT produtos, SELECT cupom ativo
    API-->>Cliente: 200 {subtotal, desconto, total}
```

### 5.3 Padrão de projeto

Camadas (MVC adaptado a API REST). A regra do desconto fica em um único serviço, `services/cupons.py::calcular_desconto`, usado tanto pela validação no carrinho quanto pelo checkout. Assim o valor mostrado ao cliente e o valor cobrado são sempre o mesmo cálculo.

### 5.4 Decisões de arquitetura (ADRs)

- **ADR-001 — Cupons no banco em vez de lista fixa no código.** Permite o CRUD pelo administrador sem novo deploy. A migração 005 copia os 10 cupons que já existiam para manter as campanhas em andamento.
- **ADR-002 — Desativar em vez de apenas excluir.** O campo `ativo` encerra uma campanha sem perder o cadastro; a exclusão continua disponível para cupons criados por engano.
- **ADR-003 — Pedido guarda o código como texto, sem chave estrangeira.** Excluir ou renomear um cupom não quebra nem altera o histórico de vendas.
- **ADR-004 — Um único serviço de cálculo.** `calcular_desconto` é usado no carrinho e no checkout, evitando divergência de valores.
- **ADR-005 — Validação em três camadas.** JavaScript (feedback imediato), Pydantic (API) e `CHECK`/`UNIQUE` no PostgreSQL (última barreira).
- **ADR-006 — Reuso do login de administrador existente.** As rotas de escrita usam o mesmo token JWT de administrador do painel de produtos, separado do token de cliente.

---

## 6. Segurança (OWASP Top 10)

### Controle 1 — Rotas de escrita só para administrador (A01: Broken Access Control)

- **Risco:** um cliente criar um cupom de 100 % para si mesmo ou apagar campanhas da loja.
- **Implementação:** `POST`, `PUT`, `DELETE`, o detalhe e a listagem de inativos exigem token de administrador (JWT com `"tipo": "admin"`). Tokens de cliente não têm esse campo e são recusados. A listagem pública mostra só cupons ativos.
- **Teste:** com o token de um cliente logado, `POST /api/cupons` com `{"codigo":"HACK10","tipo":"fixo","valor":10}` retornou 401 e nada foi gravado. Sem token, `POST /api/cupons` e `GET /api/cupons?incluir_inativos=true` também retornaram 401 (`test_rf007_validacoes_e_permissoes`).

### Controle 2 — Desconto calculado no servidor (A04: Insecure Design)

- **Risco:** o cliente alterar no navegador o valor do desconto ou usar um cupom já encerrado.
- **Implementação:** o navegador envia só o código. O servidor busca o cupom no banco, confere se está ativo, aplica compra mínima e teto e recalcula tudo de novo no checkout.
- **Teste:** criamos o cupom `TESTE5`, validamos com sucesso (desconto R$ 5,00), desativamos o cupom e validamos de novo: resposta 400 "Cupom inválido ou inexistente." e o cupom sumiu da lista pública. No checkout com `NATAL20` em R$ 200,00, o desconto gravado foi R$ 40,00, calculado pelo servidor (`test_rf007_checkout_usa_cupom_do_banco`).

### Controle 3 — Validação de entrada e prevenção de SQL Injection (A03: Injection)

- **Risco:** códigos maliciosos alterarem consultas ou gravarem dados inválidos.
- **Implementação:** o código só aceita `^[A-Z0-9]{3,40}$`; todas as consultas usam parâmetros do SQLAlchemy; o banco reforça com `UNIQUE` e `CHECK` (tipo, valor > 0, percentual ≤ 100).
- **Teste:** `POST /api/cupons/validar` com o código `' OR '1'='1` retornou 400 "Cupom inválido ou inexistente."; `POST /api/cupons` com o código `<b>x</b>` retornou 422; com percentual 150 retornou 422. No PostgreSQL, um `INSERT` direto com percentual 150 foi barrado pela restrição `ck_cupons_percentual` e um código repetido pela `uq_cupons_codigo`.

### Controle 4 — Prevenção de XSS (A03: Injection)

- **Risco:** um código ou descrição exibido na página pública executar script no navegador dos clientes.
- **Implementação:** além do formato restrito do código, `cupons.js` e `admin-cupons.js` montam cards e linhas da tabela com `createElement` e `textContent`, sem `innerHTML` com dados da API.
- **Teste:** o código `<b>x</b>` foi recusado pela API (422). Na tabela do painel e na página `/cupons`, os valores aparecem como texto puro; nenhum elemento HTML é criado a partir dos dados.
