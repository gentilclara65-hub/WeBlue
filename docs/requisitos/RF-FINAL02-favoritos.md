# RF-FINAL02 — Favoritos

## Integrantes

- Carolina Gentil Cavalcante de Lima — carolina57935596@edu.df.senac.br
- Clara Gentil Cavalcante de Lima — clara57935706@edu.df.senac.br
- Maria Jeovana Silva Sales — maria59011916@edu.df.senac.br
- Matheus David Borges Soares — matheus57132436@edu.df.senac.br

---

## 1. Identificação

- **ID:** RF-FINAL02
- **Título:** Lista de favoritos do cliente
- **Tipo:** Requisito funcional
- **Prioridade:** Média
- **Complexidade:** 5 story points
- **Última atualização:** 08/12/2026

### a) URL da aplicação (deploy online)

- **Deploy:** https://weblue-rho.vercel.app
- **Tela deste RF:** https://weblue-rho.vercel.app/favoritos (formulário e **Minha lista**)
- **Plataforma:** Vercel (região `gru1`)
- **Acesso:** público. Para usar a lista, crie uma conta em https://weblue-rho.vercel.app/cadastro e faça login em https://weblue-rho.vercel.app/login.

### b) Banco de dados online

- **BD:** PostgreSQL no Neon
- **Link:** https://console.neon.tech/app/projects/fancy-bonus-97806337
- **Acesso:** leitura para o professor (prof.edilberto.silva@gmail.com)
- **Tabela principal:** `favoritos` (chaves estrangeiras para `clientes` e `produtos`)

### c) Repositório GitHub

- **Repositório:** https://github.com/gentilclara65-hub/WeBlue
- **Branch principal:** `main`
- **Arquivos deste RF:**
  - Backend: `src/backend/app/routers/favoritos.py`, `src/backend/app/schemas/favorito.py`, `src/backend/app/models/favorito.py`
  - Frontend: `src/frontend/favoritos.html`, `src/frontend/js/favoritos.js`, `src/frontend/css/rf-final.css`
  - Banco: `database/rf-final02-favoritos-ddl.sql` e migração `008_avaliacoes_favoritos.py`
  - API: `docs/api/swagger.json` (tag **Favoritos**)
  - Testes: `src/backend/tests/test_rf_final.py`

---

## 2. Descrição e Atores

### 2.1 Descrição

O requisito de Favoritos permite que um cliente autenticado da WeBlue guarde os produtos que gostou para ver ou comprar depois. Cada item da lista liga o cliente a um produto do catálogo e pode ter uma observação pessoal de até 200 caracteres, como "presente de aniversário" ou "comprar no mês que vem". Um produto aparece uma única vez na lista de cada cliente.

Na tela **Meus favoritos** (`/favoritos`) o cliente escolhe um produto em uma lista alimentada pelo catálogo público, escreve a observação, se quiser, e adiciona. A lista ao lado mostra a foto, o nome (com link para a página do produto), o preço atual e a observação de cada favorito. Os botões **Editar observação** e **Remover** permitem alterar a anotação ou tirar o produto da lista, e a remoção pede confirmação em dois passos.

Como o nome, o preço e a foto vêm do cadastro do produto, a lista sempre mostra os dados atualizados: se o preço mudar na loja, o favorito já exibe o valor novo. Todo o CRUD é persistido no PostgreSQL (Neon) e continua disponível depois de recarregar a página ou de fechar o navegador.

### 2.2 Benefícios para o negócio

- Reduz o abandono: o cliente guarda o que gostou e volta para comprar.
- Mostra à loja quais produtos despertam mais interesse, mesmo sem venda.
- Facilita a compra de presentes, com a observação lembrando a ocasião.
- Aumenta a retenção: a lista é um motivo a mais para o cliente manter a conta e retornar.

### 2.3 Atores

#### Cliente (autenticado)
- **Papel:** adicionar produtos aos favoritos, consultar a lista, alterar a observação e remover itens.
- **Permissões:** Create, Read, Update e Delete somente sobre os favoritos dele.
- **Acesso:** `/favoritos` e a API `/api/favoritos` com token JWT.

#### Visitante (sem login)
- **Papel:** nenhum neste requisito; ao abrir `/favoritos` é convidado a entrar na conta.
- **Permissões:** nenhuma sobre os favoritos.

#### Sistema WeBlue
- **Papel:** validar os dados, impedir favorito repetido, garantir que o produto exista e esteja ativo e que cada cliente só acesse a própria lista.

### 2.4 Matriz de permissões CRUD

| Ator | Create | Read | Update | Delete |
|---|:---:|:---:|:---:|:---:|
| Cliente (seus favoritos) | Sim | Sim | Sim | Sim |
| Cliente (favoritos de outros) | Não | Não | Não | Não |
| Visitante | Não | Não | Não | Não |

### 2.5 Validações

- O produto é obrigatório, deve existir e estar ativo.
- A observação é opcional e tem no máximo 200 caracteres; espaços repetidos são normalizados.
- O mesmo produto não pode ser favoritado duas vezes pelo mesmo cliente (banco: `UNIQUE (cliente_id, produto_id)`).
- O cliente precisa estar autenticado para todas as operações.

---

## 3. Casos de Uso, Regras de Negócio e Requisitos Não Funcionais

### UC-F02a — Adicionar um produto aos favoritos

**Ator principal:** Cliente autenticado.

**Pré-condições:**
- O cliente fez login (token JWT válido na sessão).
- O produto existe e está ativo no catálogo.
- O produto ainda não está nos favoritos dele.

**Fluxo principal:**
1. O cliente abre `/favoritos`.
2. O sistema carrega o catálogo no campo **Produto** e a lista de favoritos do cliente.
3. O cliente escolhe o produto.
4. O cliente escreve uma observação (opcional); o contador mostra `n/200`.
5. O cliente clica em **Adicionar aos favoritos**.
6. O navegador valida os campos: bordas verdes quando válidos e vermelhas, com ✗ e mensagem, quando inválidos.
7. O navegador envia `POST /api/favoritos` com o token no cabeçalho `Authorization`.
8. O servidor valida os dados, confirma que o produto está ativo e que ele ainda não está na lista e grava no banco.
9. O servidor responde `201 Created` com o favorito criado.
10. A tela mostra "Produto adicionado aos favoritos.", limpa o formulário e atualiza a lista com foto, nome, preço e observação.

**Pós-condições:**
- Existe uma linha em `favoritos` ligada ao cliente e ao produto.
- O produto aparece na lista do cliente.

**Fluxos alternativos:**
- **A1 — Produto não escolhido (passo 6):** o formulário não é enviado e mostra a mensagem em vermelho; se a validação do navegador for contornada, o servidor responde `422`.
- **A2 — Produto já favoritado (passo 8):** o servidor responde `400` com "Este produto já está nos seus favoritos.".
- **A3 — Produto inexistente ou inativo (passo 8):** o servidor responde `404` com "Produto não encontrado.".
- **A4 — Sessão expirada (passo 7):** o servidor responde `401`; a tela pede que o cliente entre novamente e guarda a página para voltar depois do login.
- **A5 — Observação com mais de 200 caracteres:** o campo fica vermelho e o envio é bloqueado; o servidor também responde `422`.

### UC-F02b — Consultar, alterar e remover favoritos

**Pré-condições:** o cliente está autenticado e tem pelo menos um favorito.

**Fluxo principal (consultar):**
1. A tela chama `GET /api/favoritos` ao abrir.
2. O servidor devolve somente os favoritos do cliente do token, com nome, preço e foto do produto.
3. A lista mostra cada item; se a foto falhar, aparece a imagem padrão da loja.

**Fluxo principal (alterar):**
1. O cliente clica em **Editar observação**; o formulário recebe a observação atual e o campo de produto é ocultado.
2. O cliente altera o texto e clica em **Salvar alterações**.
3. O navegador envia `PUT /api/favoritos/{id}`; o servidor responde `200` e a lista é atualizada.

**Fluxo principal (remover):**
1. O cliente clica em **Remover**; o item pergunta "Remover dos favoritos?".
2. O cliente confirma em **Sim, remover** (ou cancela).
3. O navegador envia `DELETE /api/favoritos/{id}`; o servidor responde `204` e o item some da lista.

**Pós-condições:** o banco reflete a alteração ou a remoção.

**Fluxos alternativos:**
- **B1 — Favorito de outro cliente:** consultar, alterar ou remover um id que pertence a outra pessoa responde `404`.
- **B2 — Lista vazia:** a tela mostra "Sua lista está vazia. Escolha um produto no formulário ao lado.".
- **B3 — Cancelar a edição ou a remoção:** nada é gravado.

### Exemplos

Adicionar um favorito:

```
POST /api/favoritos
{ "produto_id": 6, "observacao": "Presente de aniversário" }

201 Created
{ "mensagem": "Produto adicionado aos favoritos.",
  "favorito": { "id": 5, "produto_id": 6, "produto_nome": "Colônia Infantil", ... } }
```

### Regras de negócio

- **RN-01:** cada cliente tem sua própria lista de favoritos.
- **RN-02:** um produto aparece uma única vez na lista de cada cliente.
- **RN-03:** só é possível favoritar produtos ativos do catálogo.
- **RN-04:** o cliente só vê, altera e remove os próprios favoritos.
- **RN-05:** a observação é opcional, tem no máximo 200 caracteres e é guardada como texto puro.
- **RN-06:** nome, preço e foto exibidos vêm sempre do cadastro atual do produto.
- **RN-07:** a lista é ordenada do favorito mais recente para o mais antigo.
- **RN-08:** a data de criação é registrada pelo servidor; alterar a observação atualiza a data de alteração.

### Requisitos não funcionais

- **RNF-01:** interface responsiva (testada em 320 px, 768 px e 1024 px ou mais).
- **RNF-02:** respostas da API em menos de 2 segundos em condições normais.
- **RNF-03:** compatível com Chrome, Firefox, Safari e Edge atuais.
- **RNF-04:** a tela mostra cinco estados: carregando, vazio, preenchido, erro e sucesso.
- **RNF-05:** mensagens de erro em português, claras para o usuário.

---

## 4. Protótipo Funcional (CRUD)

**Interface online:** https://weblue-rho.vercel.app/favoritos (exige login de cliente).

| Operação | Ação na interface | Método | Endpoint | Status esperado |
|---|---|---|---|---|
| Create | Escolher produto, observação e **Adicionar aos favoritos** | `POST` | `/api/favoritos` | `201` (`400`, `401`, `404`, `422`) |
| Read (lista) | A lista carrega ao abrir a tela | `GET` | `/api/favoritos` | `200` (`401`) |
| Read (detalhe) | Dados de um favorito | `GET` | `/api/favoritos/{id}` | `200` (`401`, `404`) |
| Update | **Editar observação** e **Salvar alterações** | `PUT` | `/api/favoritos/{id}` | `200` (`401`, `404`, `422`) |
| Delete | **Remover** e **Sim, remover** | `DELETE` | `/api/favoritos/{id}` | `204` (`401`, `404`) |

**Roteiro de teste para o professor — RF-FINAL02**

1. Acessar a página de [Favoritos](https://weblue-rho.vercel.app/favoritos).
2. Na página de favoritos, acessar a opção de entrar ou criar uma conta. Caso ainda não tenha cadastro, utilizar a página de [Cadastro](https://weblue-rho.vercel.app/cadastro).
3. Criar uma conta de cliente ou entrar utilizando uma conta já existente.
4. Após realizar o login, voltar para a página de [Favoritos](https://weblue-rho.vercel.app/favoritos).
5. Atualizar a página para carregar as informações da conta e habilitar as funcionalidades de favoritos.
6. Escolher um produto e clicar em **Adicionar aos favoritos** (Create). Conferir a inclusão do registro na tabela `favoritos` no banco de dados Neon.
7. Recarregar a página e verificar se o produto continua na lista de favoritos (Read e persistência).
8. Clicar em **Editar observação**, alterar o texto e salvar (Update). Conferir se o novo valor foi atualizado no banco de dados.
9. Clicar em **Remover** e confirmar a exclusão (Delete). Conferir se o registro foi removido do banco de dados.
10. Adicionar um produto aos favoritos e tentar adicionar o mesmo produto outra vez. Verificar se a tela apresenta uma mensagem de erro em português, informando que o produto já está nos favoritos.
**Documentação da API (obrigatória):** `docs/api/swagger.json` (OpenAPI 3.0, tag **Favoritos**), válido no editor https://editor.swagger.io.

---

## 5. Arquitetura e Decisões

### 5.1 Diagrama

```
  Navegador (HTML + CSS + JavaScript)
  /favoritos  ->  favoritos.js
        |
        |  HTTPS + JSON + Authorization: Bearer <JWT>
        v
  Vercel  ->  FastAPI (Python)
        |     api.py -> routers/favoritos.py
        |                 |-- schemas/favorito.py  (validação Pydantic)
        |                 |-- models/favorito.py   (SQLAlchemy)
        |                 `-- exigir_cliente_autenticado (JWT)
        v
  PostgreSQL (Neon)
        tabelas: clientes, produtos, favoritos
        (favoritos -> clientes, favoritos -> produtos)
```

### 5.2 Fluxo de dados

1. O cliente escolhe o produto e o JavaScript valida os campos.
2. O `fetch` envia o JSON para `/api/favoritos` com o token.
3. O FastAPI valida o token, identifica o cliente e valida o corpo com Pydantic.
4. O router confere o produto e a existência do favorito e grava a linha com SQLAlchemy.
5. O PostgreSQL aplica as restrições (`UNIQUE`, chaves estrangeiras).
6. Na listagem, a API junta `favoritos` e `produtos` para devolver nome, preço e foto atuais; a tela monta os itens com `textContent`.

### 5.3 Padrão de projeto

Arquitetura em camadas, no mesmo padrão dos demais requisitos: **rotas** (router) para o HTTP, **schemas** para entrada e validação, **modelos** para a persistência e **serviço de autenticação** compartilhado. Cada recurso fica em um arquivo próprio.

### 5.4 Decisões de arquitetura (ADRs)

- **ADR-001 — FastAPI no backend:** valida a entrada com Pydantic e gera a documentação OpenAPI, reaproveitando todo o projeto da WeBlue.
- **ADR-002 — PostgreSQL no Neon:** banco online, gratuito e já usado nos requisitos anteriores.
- **ADR-003 — Tabela de ligação com `UNIQUE (cliente_id, produto_id)`:** o banco impede o favorito repetido mesmo em duas requisições simultâneas; o código trata o erro e responde 400.
- **ADR-004 — Dados do produto lidos por junção, não copiados:** a tabela `favoritos` guarda só o vínculo e a observação, então nome, preço e foto nunca ficam desatualizados.
- **ADR-005 — Observação como único campo editável (PUT):** o produto de um favorito não muda; para trocar de produto, o cliente remove e adiciona outro. Isso mantém a regra de unicidade simples.
- **ADR-006 — Frontend estático (HTML, CSS e JavaScript puro) servido pelo FastAPI:** sem etapa de build, deploy único na Vercel.
- **ADR-007 — Resposta 404 para favorito de outro cliente:** evita revelar que o id existe (proteção contra IDOR).

---

## 6. Segurança (OWASP Top 10)

### Controle 1 — Isolamento entre clientes (A01: Broken Access Control / IDOR)

**Risco:** um cliente trocar o número na URL e ver, alterar ou remover o favorito de outra pessoa, ou ler a lista dela.

**Implementação:** toda consulta, alteração e remoção compara o dono do favorito com o cliente do token. Se não for o mesmo, a API responde 404, igual a um id inexistente. A lista também é filtrada pelo cliente do token.

**Teste:** com dois clientes de teste, o segundo tentou ler, alterar e remover o favorito do primeiro e recebeu 404 nas três chamadas; a lista do segundo veio vazia e o favorito do primeiro continuou no banco. Está coberto por teste automatizado.

### Controle 2 — Autenticação obrigatória (A07: Identification and Authentication Failures)

**Risco:** qualquer pessoa ver ou alterar listas de favoritos sem estar logada.

**Implementação:** todas as rotas exigem o token JWT do cliente. Sem token, ou com token inválido ou expirado, a API responde 401 e a tela leva o cliente de volta ao login.

**Teste:** chamadas sem o cabeçalho `Authorization` às quatro operações retornaram 401. Está coberto por teste automatizado.

### Controle 3 — Validação de entrada no servidor (A03: Injection / A04: Insecure Design)

**Risco:** enviar observação gigante, identificador inválido ou dados malformados diretamente para a API.

**Implementação:** o servidor valida o identificador do produto e o tamanho da observação com Pydantic, e o banco repete a regra de unicidade com `UNIQUE`. O acesso ao banco usa SQLAlchemy com parâmetros, sem montar SQL por concatenação de texto.

**Teste:** uma observação de 201 caracteres foi rejeitada com 422; o favorito repetido foi rejeitado com 400; produto inexistente respondeu 404. Está coberto por teste automatizado.

### Controle 4 — Prevenção de XSS (A03: Injection)

**Risco:** uma observação com código JavaScript executar no navegador de quem abrir a lista.

**Implementação:** a tela mostra nome, preço e observação usando `textContent` (texto puro) e nunca `innerHTML`; o link do produto usa o identificador numérico codificado na URL.

**Teste:** foi enviada a observação `<img src=x onerror=...>`; nenhum script rodou e o texto apareceu literalmente na lista.

### Controle 5 — Segredos fora do repositório (A05: Security Misconfiguration)

**Risco:** senha do banco ou chave de assinatura do token vazarem pelo GitHub.

**Implementação:** a conexão com o Neon e a chave do JWT ficam em variáveis de ambiente da Vercel. O `.env` está no `.gitignore` e o repositório traz apenas o `.env.example`, sem valores reais.

**Teste:** a busca por arquivos `.env` no histórico do Git não encontrou nenhum, e a aplicação publicada funciona porque as variáveis estão configuradas na Vercel.
