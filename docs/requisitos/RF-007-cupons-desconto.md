# RF-007 — Cupons de Desconto

## Integrantes

- Carolina Gentil Cavalcante de Lima — carolina57935596@edu.df.senac.br
- Clara Gentil Cavalcante de Lima — clara57935706@edu.df.senac.br
- Maria Jeovana Silva Sales — maria59011916@edu.df.senac.br
- Matheus David Borges Soares — matheus57132436@edu.df.senac.br

---

## 1. Identificação

- **ID:** RF-007
- **Título:** Consulta e aplicação de cupons de desconto
- **Sistema:** WeBlue — loja virtual de beleza e cuidados pessoais
- **Prioridade:** Média
- **Complexidade:** 5 story points

### a) URL da aplicação (deploy online)

- **Página de cupons:** https://weblue-rho.vercel.app/cupons
- **Aplicação do cupom:** https://weblue-rho.vercel.app/carrinho (seção "Cupom de desconto")
- **Documentação interativa da API:** https://weblue-rho.vercel.app/docs
- **Plataforma:** Vercel (região `gru1`, São Paulo)
- **Acesso:** público; consultar e testar cupons não exige login. Finalizar a compra com cupom exige conta (RF-006).

### b) Banco de dados online

- **BD:** PostgreSQL no Neon (projeto "WeBlue SITE", região AWS São Paulo)
- **Link:** ⚠️ PREENCHER com o link do projeto no console do Neon
- **Acesso:** leitura para o professor (prof.edilberto.silva@gmail.com)
- **Onde o cupom fica gravado:** tabela `pedidos`, colunas `cupom_codigo`, `valor_subtotal` e `valor_desconto` (migração `004_pedido_cupom.py`)

### c) Repositório GitHub

- **Repositório:** https://github.com/gentilclara65-hub/WeBlue
- **Branch principal:** `main`
- **Arquivos deste RF:**
  - Interface: `src/frontend/cupons.html`, `src/frontend/css/cupons.css`, `src/frontend/js/cupons.js` e a seção de cupom de `src/frontend/carrinho.html` / `js/carrinho.js`
  - API: `src/backend/app/routers/cupons.py` e `src/backend/app/schemas/cupom.py`
  - Regra de cálculo: `src/backend/app/services/cupons.py`
  - Banco: `src/backend/migrations/versions/004_pedido_cupom.py`

---

## 2. Descrição e Atores

### 2.1 Descrição

O RF-007 permite que o cliente conheça os cupons da WeBlue e use um deles para baixar o valor da compra. A página **Cupons especiais para você** lista os cupons disponíveis em cartões com o código, o tipo de desconto (percentual ou valor fixo), a compra mínima e, nos percentuais, o limite máximo de desconto. Cada cartão tem um botão para copiar o código.

No carrinho, o cliente digita o código e clica em **Aplicar**. O navegador envia o código e os itens do carrinho para a API, que busca os preços no banco, calcula o subtotal e devolve o desconto e o novo total, ou uma mensagem explicando por que o cupom não vale (código inexistente, compra abaixo do mínimo ou produto indisponível). O cupom aplicado fica salvo no navegador e é revalidado sempre que o carrinho muda; o cliente pode removê-lo a qualquer momento.

Ao finalizar a compra (RF-006), o servidor calcula o desconto de novo, sem confiar no valor mostrado na tela, e grava no pedido o código usado, o subtotal e o desconto. Os cupons e suas regras estão definidos no código da API (`services/cupons.py`), o que garante que todas as telas e o checkout usem exatamente a mesma regra.

### 2.2 Benefícios para o negócio

- Estimula a compra e aumenta o ticket médio com a exigência de valor mínimo.
- Limita o custo da promoção com o teto de desconto nos cupons percentuais.
- Mostra ao cliente, antes de pagar, quanto ele vai economizar.
- Registra em cada pedido qual cupom foi usado, permitindo medir o resultado das campanhas.

### 2.3 Atores

#### Visitante ou cliente

- **Papel:** consultar cupons, aplicar, trocar e remover o cupom do carrinho.
- **Permissões:** Read dos cupons; Create, Update e Delete do cupom aplicado ao próprio carrinho.
- **Acesso:** `/cupons` e `/carrinho`.

#### Cliente autenticado

- **Papel:** finalizar a compra com o cupom, que fica gravado no pedido.
- **Permissões:** Create do pedido com cupom (RF-006).

#### Equipe WeBlue (administração)

- **Papel:** definir os cupons e suas regras.
- **Permissões:** manutenção do arquivo `services/cupons.py`, publicada por deploy.

#### Sistema WeBlue

- **Papel:** validar o código, calcular o desconto e recalcular tudo no checkout.

### 2.4 Matriz de permissões CRUD

| Operação | Onde acontece | Visitante / cliente | Equipe WeBlue |
|---|---|:---:|:---:|
| Read — listar cupons disponíveis | `GET /api/cupons` | ✅ | ✅ |
| Create — aplicar cupom ao carrinho | `POST /api/cupons/validar` + navegador | ✅ | — |
| Update — trocar o cupom ou revalidar após mudar o carrinho | `POST /api/cupons/validar` + navegador | ✅ | — |
| Delete — remover o cupom do carrinho | Navegador | ✅ | — |
| Gravar cupom no pedido | `POST /api/pedidos/checkout` | ✅ (logado) | — |
| Cadastrar, alterar ou excluir cupons | Código da API (`services/cupons.py`) | ❌ | ✅ |

### 2.5 Validações

- Código obrigatório, de 1 a 40 caracteres; aceito em maiúsculas ou minúsculas e sem espaços nas pontas.
- O carrinho precisa ter ao menos um item, com `produto_id` e `quantidade` maiores que zero.
- Todos os produtos precisam existir e estar ativos.
- O subtotal, calculado com os preços do banco, precisa atingir a compra mínima do cupom.

---

## 3. Casos de Uso, Regras de Negócio e Requisitos Não Funcionais

### UC-007 — Aplicar um cupom de desconto

**Pré-condições**

- Carrinho com ao menos um produto ativo.

**Fluxo principal**

1. O cliente abre **Cupons** pela página inicial; a página mostra "Carregando cupons..." e depois os cartões dos cupons e o total disponível.
2. Escolhe um cupom, confere a compra mínima e clica no botão de copiar; o botão muda para "Copiado!".
3. Abre **Meu carrinho** e cola o código no campo "Cupom de desconto".
4. Clica em **Aplicar**; a mensagem "Validando seu cupom..." aparece.
5. O navegador envia o código e os itens para `POST /api/cupons/validar`.
6. A API busca os produtos no banco, calcula o subtotal e confere a compra mínima.
7. A API calcula o desconto (percentual com teto, ou valor fixo) e o total.
8. A tela mostra "Cupom validado com sucesso!", o desconto e o novo total no resumo, e exibe o botão **Remover cupom**.
9. Se o cliente mudar as quantidades, o cupom é validado de novo e os valores são atualizados.
10. Ao finalizar a compra, o servidor recalcula o desconto e grava o cupom no pedido.

**Pós-condições**

- Cupom guardado no navegador enquanto o carrinho existir.
- Após a compra, `cupom_codigo`, `valor_subtotal` e `valor_desconto` gravados no pedido.

**Fluxos alternativos**

- **FA-01 — Código inexistente:** 400 "Cupom inválido ou inexistente."; o campo é limpo.
- **FA-02 — Compra abaixo do mínimo:** 400 "Este cupom exige uma compra mínima de R$ X."
- **FA-03 — Produto indisponível:** 400 "O produto "…" não está disponível."
- **FA-04 — Campo vazio:** a tela mostra "Digite um código de cupom." sem chamar a API.
- **FA-05 — Carrinho vazio:** "Adicione produtos ao carrinho antes de aplicar um cupom."; se o carrinho esvaziar depois, aparece "Cupom removido porque o carrinho está vazio."
- **FA-06 — Carrinho mudou e o cupom deixou de valer:** o cupom é retirado e a mensagem da API é exibida em vermelho.
- **FA-07 — Falha ao carregar a página de cupons:** a página mostra a mensagem de erro e o contador "Indisponível".

### Exemplo

O cliente coloca no carrinho o Kit Completo de Maquiagem (R$ 399,90) e aplica `kit15`. O KIT15 dá 15% com compra mínima de R$ 180,00 e teto de R$ 35,00. Como 15% de R$ 399,90 seria R$ 59,99, vale o teto: desconto de R$ 35,00 e total de R$ 364,90.

### Regras de negócio

- **RN-01:** Cada pedido aceita no máximo um cupom.
- **RN-02:** Cupom percentual tem teto de desconto; cupom fixo desconta o valor cheio.
- **RN-03:** O cupom só vale se o subtotal atingir a compra mínima.
- **RN-04:** O desconto nunca passa do subtotal (o total não fica negativo).
- **RN-05:** Valores arredondados para 2 casas decimais (meio para cima).
- **RN-06:** O subtotal usado na validação vem dos preços do banco, não da tela.
- **RN-07:** O desconto é recalculado no checkout; o valor mostrado no navegador não é usado.
- **RN-08:** O código não diferencia maiúsculas e minúsculas.

### Requisitos não funcionais

- **RNF-01:** Página de cupons e carrinho responsivos em 320 px, 768 px e 1024 px ou mais.
- **RNF-02:** Validação do cupom em menos de 1 segundo.
- **RNF-03:** Compatível com Chrome, Firefox, Safari e Edge.
- **RNF-04:** Mensagens em português, com cor de sucesso (verde) e de erro (vermelho).
- **RNF-05:** Uma única regra de cálculo (`services/cupons.py`) para a tela e para o checkout.

---

## 4. Protótipo Funcional

| Operação | Ação na interface | Método e rota | Resposta |
|---|---|---|---|
| Read | Abrir a página **Cupons** | `GET /api/cupons` | `200` com `total` e lista de cupons |
| Create | **Aplicar** no carrinho | `POST /api/cupons/validar` | `200` / `400` / `404` / `422` |
| Update | Mudar quantidades ou aplicar outro código | `POST /api/cupons/validar` | `200` / `400` |
| Delete | **Remover cupom** | Navegador | "Cupom removido." |
| Gravação | **Finalizar pedido** com cupom | `POST /api/pedidos/checkout` | `200` / `400` |

**Exemplo real (site publicado):**

```http
POST /api/cupons/validar
Content-Type: application/json

{"codigo": "kit15", "itens": [{"produto_id": 7, "quantidade": 1}]}
```

```json
{"valido": true, "codigo": "KIT15", "subtotal": 399.9, "desconto": 35.0, "total": 364.9, "mensagem": "Cupom aplicado com sucesso!"}
```

- **Documentação da API:** as duas rotas estão na documentação interativa do FastAPI em https://weblue-rho.vercel.app/docs.
- **Estados de tela:** carregando ("Carregando cupons...", "Validando seu cupom..."), vazio ("Não há cupons disponíveis no momento."), erro (mensagem vermelha e contador "Indisponível"), sucesso ("Cupom validado com sucesso!") e preenchido (cartões dos cupons).

**Limitação conhecida:** os cupons são definidos no código da API; ainda não há tela para o administrador cadastrar, alterar ou excluir cupons.

---

## 5. Arquitetura e Decisões

### 5.1 Diagrama de arquitetura

```mermaid
flowchart LR
    subgraph Navegador
        PC[cupons.html + cupons.js]
        CA[carrinho.html + carrinho.js]
        LS[(localStorage<br/>weblue-cupom)]
        CA <--> LS
    end

    subgraph Vercel["Vercel — FastAPI (Python)"]
        RC[routers/cupons.py]
        SC[services/cupons.py<br/>CUPONS + calcular_desconto]
        RP[routers/pedidos.py<br/>checkout]
    end

    DB[(Neon PostgreSQL<br/>produtos · pedidos)]

    PC -- "GET /api/cupons" --> RC
    CA -- "POST /api/cupons/validar" --> RC
    RC --> SC
    RC -- "preços dos produtos" --> DB
    RP --> SC
    RP -- "grava cupom_codigo e valor_desconto" --> DB
```

### 5.2 Fluxo de dados da validação

```mermaid
sequenceDiagram
    actor Cliente
    participant UI as carrinho.js
    participant API as FastAPI
    participant BD as Neon

    Cliente->>UI: digita KIT15 e clica em Aplicar
    UI->>API: POST /api/cupons/validar {codigo, itens}
    API->>API: valida o corpo (Pydantic)
    API->>BD: SELECT produtos WHERE id IN (...)
    BD-->>API: preços e status
    API->>API: subtotal, mínimo, desconto com teto, total
    alt cupom válido
        API-->>UI: 200 {desconto, total}
        UI->>UI: salva o cupom e atualiza o resumo
    else cupom inválido
        API-->>UI: 400 {detail}
        UI->>UI: limpa o campo e mostra o erro
    end
```

### 5.3 Padrão de projeto

Camadas (MVC adaptado a API REST). A regra de desconto fica isolada em um **serviço** (`services/cupons.py`), usado tanto pela rota de validação quanto pelo checkout. As rotas fazem o papel de controlador e os schemas Pydantic definem o contrato de entrada. Isolar a regra evita que a tela e o checkout calculem descontos diferentes.

### 5.4 Decisões de arquitetura (ADRs)

- **ADR-001 — Cupons definidos no código.** São poucos cupons de campanha; mantê-los versionados no repositório garante a mesma regra em todos os ambientes e dispensa uma tela de administração nesta versão.
- **ADR-002 — Validação no servidor com os preços do banco.** O navegador manda só código e itens; o subtotal é sempre calculado pela API.
- **ADR-003 — Recalcular no checkout.** O desconto mostrado na tela é informativo; o valor cobrado é recalculado na transação do pedido.
- **ADR-004 — `Decimal` com arredondamento meio para cima.** Evita erros de ponto flutuante em dinheiro.
- **ADR-005 — Cupom aplicado no `localStorage`.** O cupom sobrevive ao recarregar a página e é revalidado a cada mudança do carrinho.

---

## 6. Segurança (OWASP Top 10)

### Controle 1 — Desconto calculado só no servidor (A04: Insecure Design)

- **Risco:** o cliente alterar no navegador o valor do desconto ou do total e pagar menos.
- **Implementação:** a API recebe apenas o código e os itens; subtotal e desconto são calculados com os preços do banco, e o checkout repete o cálculo antes de gravar o pedido.
- **Teste:** enviamos ao checkout o cupom KIT15 com os campos falsos `"desconto": 399` e `"valor_total": 1`. O pedido foi gravado com desconto de R$ 35,00 e total de R$ 364,90, os valores corretos da regra.

### Controle 2 — Regras do cupom aplicadas pelo servidor (A04 / A01)

- **Risco:** usar um cupom fora das condições (abaixo do mínimo, com produto indisponível ou com código inventado).
- **Implementação:** a função `calcular_desconto` confere existência do código, compra mínima e teto; a rota recusa produtos inativos.
- **Teste:** no site publicado, `WEBLUE25` com um produto de R$ 59,90 respondeu 400 "Este cupom exige uma compra mínima de R$ 250.00."; o cupom com um produto inativo respondeu 400 "O produto "Espuma de Barbear Masculina" não está disponível."; quantidade `-5` respondeu 422.

### Controle 3 — SQL Injection (A03: Injection)

- **Risco:** um código de cupom com comandos SQL acessar ou apagar dados.
- **Implementação:** o código do cupom é comparado com a lista em memória e nunca vai para uma consulta SQL; a consulta dos produtos usa o SQLAlchemy com parâmetros.
- **Teste:** no site publicado, o código `' OR '1'='1` respondeu 400 "Cupom inválido ou inexistente." e nenhum desconto foi concedido.

### Controle 4 — Prevenção de XSS (A03: Injection)

- **Risco:** um código ou mensagem com HTML/JavaScript executar na página.
- **Implementação:** `cupons.js` e `carrinho.js` exibem códigos e mensagens com `textContent`; nenhum dos dois usa `innerHTML`. A API não devolve o código digitado nas mensagens de erro.
- **Teste:** no site publicado, o código `<script>alert(1)</script>` respondeu 400 "Cupom inválido ou inexistente.", sem repetir o texto enviado. No carrinho, um item com nome contendo `<img src=x onerror=...>` foi exibido como texto e nenhum script rodou.
