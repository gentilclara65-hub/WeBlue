# RF-FINAL01 — Avaliações de Produtos

## Integrantes

- Carolina Gentil Cavalcante de Lima — carolina57935596@edu.df.senac.br
- Clara Gentil Cavalcante de Lima — clara57935706@edu.df.senac.br
- Maria Jeovana Silva Sales — maria59011916@edu.df.senac.br
- Matheus David Borges Soares — matheus57132436@edu.df.senac.br

---

## 1. Identificação

- **ID:** RF-FINAL01
- **Título:** Avaliações de produtos (nota de 1 a 5 e comentário)
- **Tipo:** Requisito funcional
- **Prioridade:** Média
- **Complexidade:** 5 story points
- **Última atualização:** 08/12/2026

### a) URL da aplicação (deploy online)

- **Deploy:** https://weblue-rho.vercel.app
- **Tela deste RF:** https://weblue-rho.vercel.app/avaliacoes (formulário e **Minhas avaliações**)
- **Plataforma:** Vercel (região `gru1`)
- **Acesso:** público. Para avaliar, crie uma conta em https://weblue-rho.vercel.app/cadastro e faça login em https://weblue-rho.vercel.app/login. A lista pública de avaliações de um produto (`GET /api/avaliacoes/produto/{id}`) não exige login.

### b) Banco de dados online

- **BD:** PostgreSQL no Neon
- **Link:** https://console.neon.tech/app/projects/fancy-bonus-97806337
- **Acesso:** leitura para o professor (prof.edilberto.silva@gmail.com)
- **Tabela principal:** `avaliacoes` (chaves estrangeiras para `clientes` e `produtos`)

### c) Repositório GitHub

- **Repositório:** https://github.com/gentilclara65-hub/WeBlue
- **Branch principal:** `main`
- **Arquivos deste RF:**
  - Backend: `src/backend/app/routers/avaliacoes.py`, `src/backend/app/schemas/avaliacao.py`, `src/backend/app/models/avaliacao.py`
  - Frontend: `src/frontend/avaliacoes.html`, `src/frontend/js/avaliacoes.js`, `src/frontend/css/rf-final.css`
  - Banco: `database/rf-final01-avaliacoes-ddl.sql` e migração `008_avaliacoes_favoritos.py`
  - API: `docs/api/swagger.json` (tag **Avaliações**)
  - Testes: `src/backend/tests/test_rf_final.py`

---

## 2. Descrição e Atores

### 2.1 Descrição

O requisito de Avaliações de Produtos permite que um cliente autenticado da WeBlue registre a sua opinião sobre um produto do catálogo. A avaliação é composta por uma nota inteira de 1 a 5 estrelas e por um comentário opcional de até 500 caracteres. Cada cliente pode avaliar um produto uma única vez; se mudar de ideia, edita a avaliação existente em vez de criar outra.

Na tela **Minhas avaliações** (`/avaliacoes`) o cliente escolhe o produto em uma lista alimentada pelo catálogo público, marca a nota e escreve o comentário. A lista ao lado mostra todas as avaliações dele, da mais recente para a mais antiga, com as estrelas, o comentário e a data. Cada item tem os botões **Editar** e **Excluir**; a exclusão pede uma confirmação em dois passos antes de apagar o registro.

Além da área do cliente, a API oferece uma rota pública que lista todas as avaliações de um produto junto com a nota média. Essa rota permite que a loja mostre a opinião de outros compradores sem exigir login e é a base para exibir a média de estrelas na vitrine em evoluções futuras. Todo o CRUD é persistido no PostgreSQL (Neon) e continua disponível depois de recarregar a página.

### 2.2 Benefícios para o negócio

- Gera prova social: a opinião de outros clientes ajuda quem ainda está decidindo a compra.
- Dá à loja um retorno direto sobre a qualidade de cada produto (nota média e comentários).
- Aumenta o engajamento: o cliente volta à loja para opinar sobre o que comprou.
- Ajuda a identificar produtos com problema antes que virem devolução ou reclamação.

### 2.3 Atores

#### Cliente (autenticado)
- **Papel:** avaliar produtos, consultar, alterar e excluir as próprias avaliações.
- **Permissões:** Create, Read, Update e Delete somente sobre as avaliações dele.
- **Acesso:** `/avaliacoes` e a API `/api/avaliacoes` com token JWT.

#### Visitante (sem login)
- **Papel:** ler as avaliações públicas e a média de um produto.
- **Permissões:** Read em `GET /api/avaliacoes/produto/{id}`. Não cria, altera nem exclui.

#### Sistema WeBlue
- **Papel:** validar a nota, impedir avaliação duplicada, garantir que o produto exista e esteja ativo e que cada cliente só acesse as próprias avaliações.

### 2.4 Matriz de permissões CRUD

| Ator | Create | Read | Update | Delete |
|---|:---:|:---:|:---:|:---:|
| Cliente (suas avaliações) | Sim | Sim | Sim | Sim |
| Cliente (avaliações de outros) | Não | Somente a lista pública do produto | Não | Não |
| Visitante | Não | Somente a lista pública do produto | Não | Não |

### 2.5 Validações

- A nota é obrigatória e deve ser um inteiro entre 1 e 5.
- O comentário é opcional e tem no máximo 500 caracteres; espaços repetidos são normalizados e um comentário vazio vira "sem comentário".
- O produto deve existir e estar ativo.
- O cliente não pode avaliar o mesmo produto duas vezes (banco: restrição `UNIQUE (cliente_id, produto_id)`).
- O cliente precisa estar autenticado para criar, listar, detalhar, alterar e excluir.

---

## 3. Casos de Uso, Regras de Negócio e Requisitos Não Funcionais

### UC-F01a — Avaliar um produto

**Ator principal:** Cliente autenticado.

**Pré-condições:**
- O cliente fez login (token JWT válido na sessão).
- O produto existe e está ativo no catálogo.
- O cliente ainda não avaliou esse produto.

**Fluxo principal:**
1. O cliente abre `/avaliacoes`.
2. O sistema carrega o catálogo no campo **Produto** e as avaliações já feitas pelo cliente.
3. O cliente escolhe o produto.
4. O cliente marca a nota de 1 a 5 estrelas.
5. O cliente escreve um comentário (opcional); o contador mostra `n/500`.
6. O cliente clica em **Enviar avaliação**.
7. O navegador valida os campos: bordas verdes quando válidos e vermelhas, com ✗ e mensagem, quando inválidos.
8. O navegador envia `POST /api/avaliacoes` com o token no cabeçalho `Authorization`.
9. O servidor valida os dados, confirma que o produto está ativo e que não há avaliação anterior e grava no banco.
10. O servidor responde `201 Created` com a avaliação criada.
11. A tela mostra "Avaliação registrada com sucesso.", limpa o formulário e atualiza a lista.

**Pós-condições:**
- Existe uma linha em `avaliacoes` ligada ao cliente e ao produto.
- A avaliação aparece em **Minhas avaliações** e na lista pública do produto.

**Fluxos alternativos:**
- **A1 — Dados inválidos (passo 7 ou 9):** sem produto ou sem nota, o formulário não é enviado e mostra a mensagem em vermelho; se a validação do navegador for contornada, o servidor responde `422`.
- **A2 — Produto já avaliado (passo 9):** o servidor responde `400` com "Você já avaliou este produto. Edite a avaliação existente.".
- **A3 — Produto inexistente ou inativo (passo 9):** o servidor responde `404` com "Produto não encontrado.".
- **A4 — Sessão expirada (passo 8):** o servidor responde `401`; a tela pede que o cliente entre novamente e guarda a página para voltar depois do login.
- **A5 — Falha de rede:** a chamada à API é tratada com `try/catch` e a tela mostra a mensagem de erro sem perder o que foi digitado.

### UC-F01b — Consultar, alterar e excluir a avaliação

**Pré-condições:** o cliente está autenticado e já tem pelo menos uma avaliação.

**Fluxo principal (consultar):**
1. A tela chama `GET /api/avaliacoes` ao abrir.
2. O servidor devolve somente as avaliações do cliente do token.
3. A lista mostra produto, estrelas, comentário e data.

**Fluxo principal (alterar):**
1. O cliente clica em **Editar**; o formulário recebe a nota e o comentário atuais e o campo de produto é ocultado.
2. O cliente muda a nota ou o comentário e clica em **Salvar alterações**.
3. O navegador envia `PUT /api/avaliacoes/{id}`; o servidor responde `200` e a lista é atualizada.

**Fluxo principal (excluir):**
1. O cliente clica em **Excluir**; o item pergunta "Excluir esta avaliação?".
2. O cliente confirma em **Sim, excluir** (ou cancela).
3. O navegador envia `DELETE /api/avaliacoes/{id}`; o servidor responde `204` e o item some da lista.

**Pós-condições:** o banco reflete a alteração ou a exclusão.

**Fluxos alternativos:**
- **B1 — Avaliação de outro cliente:** consultar, alterar ou excluir um id que pertence a outra pessoa responde `404`, como se não existisse.
- **B2 — Cancelar a edição ou a exclusão:** nada é gravado.

### Exemplos

Criar uma avaliação:

```
POST /api/avaliacoes
{ "produto_id": 9, "nota": 5, "comentario": "Textura leve e absorve rápido." }

201 Created
{ "mensagem": "Avaliação registrada com sucesso.",
  "avaliacao": { "id": 12, "produto_id": 9, "nota": 5, ... } }
```

### Regras de negócio

- **RN-01:** a nota é um inteiro de 1 a 5.
- **RN-02:** cada cliente avalia cada produto uma única vez.
- **RN-03:** só é possível avaliar produtos ativos do catálogo.
- **RN-04:** o cliente só vê, altera e exclui as próprias avaliações.
- **RN-05:** o comentário é opcional, tem no máximo 500 caracteres e é guardado como texto puro.
- **RN-06:** a lista pública de um produto traz todas as avaliações dele e a nota média com uma casa decimal; sem avaliações a média é vazia.
- **RN-07:** a data de criação é registrada pelo servidor; alterar a avaliação atualiza a data de alteração.

### Requisitos não funcionais

- **RNF-01:** interface responsiva (testada em 320 px, 768 px e 1024 px ou mais).
- **RNF-02:** respostas da API em menos de 2 segundos em condições normais.
- **RNF-03:** compatível com Chrome, Firefox, Safari e Edge atuais.
- **RNF-04:** a tela mostra cinco estados: carregando, vazio, preenchido, erro e sucesso.
- **RNF-05:** mensagens de erro em português, claras para o usuário.

---

## 4. Protótipo Funcional (CRUD)

**Interface online:** https://weblue-rho.vercel.app/avaliacoes (exige login de cliente).

| Operação | Ação na interface | Método | Endpoint | Status esperado |
|---|---|---|---|---|
| Create | Escolher produto, nota, comentário e **Enviar avaliação** | `POST` | `/api/avaliacoes` | `201` (`400`, `401`, `404`, `422`) |
| Read (lista) | A lista carrega ao abrir a tela | `GET` | `/api/avaliacoes` | `200` (`401`) |
| Read (detalhe) | Dados de uma avaliação | `GET` | `/api/avaliacoes/{id}` | `200` (`401`, `404`) |
| Read (público) | Avaliações e média de um produto | `GET` | `/api/avaliacoes/produto/{id}` | `200` (`404`) |
| Update | **Editar**, mudar nota ou comentário e **Salvar alterações** | `PUT` | `/api/avaliacoes/{id}` | `200` (`401`, `404`, `422`) |
| Delete | **Excluir** e **Sim, excluir** | `DELETE` | `/api/avaliacoes/{id}` | `204` (`401`, `404`) |


### Roteiro de teste para o professor — RF-FINAL01

1. Acesse a página de [Avaliações de Produtos](https://weblue-rho.vercel.app/avaliacoes).
2. Na página de avaliações, clique na opção de entrar ou criar uma conta.
3. Faça o cadastro de uma nova conta ou entre utilizando uma conta já existente.
4. Após realizar o login, volte para a página de [Avaliações de Produtos](https://weblue-rho.vercel.app/avaliacoes).
5. Atualize a página para carregar as informações da conta e habilitar as funcionalidades de avaliação.
6. Escolha um produto disponível na página e realize uma avaliação, informando a nota e, se desejar, um comentário.
7. Envie a avaliação e verifique se ela aparece corretamente na página.
8. Atualize a página novamente e confira se a avaliação continua aparecendo, confirmando que os dados foram salvos.
9. Teste também a edição e a exclusão da própria avaliação, verificando se as alterações são aplicadas corretamente.
**Documentação da API (obrigatória):** `docs/api/swagger.json` (OpenAPI 3.0, tag **Avaliações**), válido no editor https://editor.swagger.io.

---

## 5. Arquitetura e Decisões

### 5.1 Diagrama

```
  Navegador (HTML + CSS + JavaScript)
  /avaliacoes  ->  avaliacoes.js
        |
        |  HTTPS + JSON + Authorization: Bearer <JWT>
        v
  Vercel  ->  FastAPI (Python)
        |     api.py -> routers/avaliacoes.py
        |                 |-- schemas/avaliacao.py  (validação Pydantic)
        |                 |-- models/avaliacao.py   (SQLAlchemy)
        |                 `-- exigir_cliente_autenticado (JWT)
        v
  PostgreSQL (Neon)
        tabelas: clientes, produtos, avaliacoes
        (avaliacoes -> clientes, avaliacoes -> produtos)
```

### 5.2 Fluxo de dados

1. O cliente preenche o formulário e o JavaScript valida os campos.
2. O `fetch` envia o JSON para `/api/avaliacoes` com o token.
3. O FastAPI valida o token, identifica o cliente e valida o corpo com Pydantic.
4. O router consulta o produto e as avaliações existentes e grava a nova linha com SQLAlchemy.
5. O PostgreSQL aplica as restrições (`CHECK`, `UNIQUE`, chaves estrangeiras).
6. A API devolve JSON e a tela atualiza a lista usando `textContent`.

### 5.3 Padrão de projeto

Arquitetura em camadas, no mesmo padrão dos demais requisitos: **rotas** (router) para o HTTP, **schemas** para entrada e validação, **modelos** para a persistência e **serviço de autenticação** compartilhado. Cada recurso fica em um arquivo próprio, o que facilita testar e evoluir.

### 5.4 Decisões de arquitetura (ADRs)

- **ADR-001 — FastAPI no backend:** valida a entrada com Pydantic e gera a documentação OpenAPI, reaproveitando todo o projeto da WeBlue.
- **ADR-002 — PostgreSQL no Neon:** banco online, gratuito e já usado nos requisitos anteriores; atende ao requisito de persistência fora da máquina local.
- **ADR-003 — Restrições no banco além da validação no código:** `CHECK (nota 1 a 5)` e `UNIQUE (cliente_id, produto_id)` garantem a regra mesmo se alguém chamar a API por fora da tela.
- **ADR-004 — Rota pública separada para as avaliações do produto:** `GET /api/avaliacoes/produto/{id}` não exige login e não expõe dados do cliente (nome, e-mail), apenas nota, comentário e datas.
- **ADR-005 — Frontend estático (HTML, CSS e JavaScript puro) servido pelo próprio FastAPI:** sem etapa de build, deploy único na Vercel.
- **ADR-006 — Respostas 404 para avaliação de outro cliente:** evita revelar que o id existe (proteção contra IDOR).

---

## 6. Segurança (OWASP Top 10)

### Controle 1 — Isolamento entre clientes (A01: Broken Access Control / IDOR)

**Risco:** um cliente trocar o número na URL e ver, alterar ou apagar a avaliação de outra pessoa.

**Implementação:** toda consulta, alteração e exclusão compara o dono da avaliação com o cliente do token. Se não for o mesmo, a API responde 404, igual a um id inexistente. A lista também é filtrada pelo cliente do token.

**Teste:** com dois clientes de teste, o segundo tentou ler, alterar e excluir a avaliação do primeiro e recebeu 404 nas três chamadas; a nota original permaneceu intacta no banco. Está coberto por teste automatizado.

### Controle 2 — Autenticação obrigatória (A07: Identification and Authentication Failures)

**Risco:** qualquer pessoa criar ou apagar avaliações sem estar logada.

**Implementação:** as rotas de criar, listar, detalhar, alterar e excluir exigem o token JWT do cliente. Sem token, ou com token inválido ou expirado, a API responde 401. Só a lista pública de um produto é aberta, e ela não devolve dados pessoais.

**Teste:** chamadas sem o cabeçalho `Authorization` às quatro operações retornaram 401. Está coberto por teste automatizado.

### Controle 3 — Validação de entrada no servidor (A03: Injection / A04: Insecure Design)

**Risco:** enviar nota 99, comentário gigante ou dados malformados diretamente para a API, sem passar pela tela.

**Implementação:** o servidor valida a nota (inteiro de 1 a 5), o tamanho do comentário e o identificador do produto com Pydantic, e o banco repete a regra com `CHECK` e `UNIQUE`. O acesso ao banco usa SQLAlchemy com parâmetros, sem montar SQL por concatenação de texto.

**Teste:** notas 0, 6 e -1 foram rejeitadas com 422; a segunda avaliação do mesmo produto foi rejeitada com 400; nenhum desses valores chegou ao banco. Está coberto por teste automatizado.

### Controle 4 — Prevenção de XSS (A03: Injection)

**Risco:** um comentário com código JavaScript executar no navegador de quem abrir a lista.

**Implementação:** a tela mostra nome do produto e comentário usando `textContent` (texto puro) e nunca `innerHTML`. O comentário é guardado exatamente como foi digitado.

**Teste:** foi enviado o comentário `<img src=x onerror=...>`; nenhum script rodou e o texto apareceu literalmente na lista.

### Controle 5 — Segredos fora do repositório (A05: Security Misconfiguration)

**Risco:** senha do banco ou chave de assinatura do token vazarem pelo GitHub.

**Implementação:** a conexão com o Neon e a chave do JWT ficam em variáveis de ambiente da Vercel. O `.env` está no `.gitignore` e o repositório traz apenas o `.env.example`, sem valores reais.

**Teste:** a busca por arquivos `.env` no histórico do Git não encontrou nenhum, e a aplicação publicada funciona porque as variáveis estão configuradas na Vercel.
