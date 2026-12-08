# WeBlue

Loja virtual de cosméticos criada como projeto de Laboratório de Inovação III.

O repositório reúne uma aplicação web com frontend em HTML, CSS e JavaScript, API em FastAPI e persistência em MySQL (local) ou PostgreSQL (produção, via Neon).

**Site publicado:** https://weblue-rho.vercel.app

> **Estado do projeto:** cadastro, autenticação de clientes e administradores, catálogo, área administrativa, carrinho e checkout, cupons de desconto, vale-presente, avaliações de produtos, favoritos e recuperação de senha estão implementados. O pagamento é simulado; não use dados reais de cartão nem considere a aplicação pronta para processar vendas reais.

## Requisitos documentados

| Requisito | Documento | Tela |
|---|---|---|
| RF-001 — Cadastro de cliente | [documento](./docs/requisitos/RF-001-cadastro-cliente.md) | [/cadastro](https://weblue-rho.vercel.app/cadastro) |
| RF-002 — Login do cliente | [documento](./docs/requisitos/RF-02-login-cliente.md) | [/login](https://weblue-rho.vercel.app/login) |
| RF-003 — Recuperação de senha | [documento](./docs/requisitos/RF-003-recuperacao-senha.md) | |
| RF-004 — Home e vitrine de produtos | [documento](./docs/requisitos/RF-004-home-vitrine-produtos.md) | [/home](https://weblue-rho.vercel.app/home) |
| RF-006 — Carrinho e checkout | [documento](./docs/requisitos/RF-006-carrinho-checkout.md) | [/carrinho](https://weblue-rho.vercel.app/carrinho) |
| RF-007 — Cupons de desconto | [documento](./docs/requisitos/RF-007-cupons-desconto.md) | [/cupons](https://weblue-rho.vercel.app/cupons) |
| RF-008 — Vale-presente | [documento](./docs/requisitos/RF-008-vale-presente.md) | [/vale-compras](https://weblue-rho.vercel.app/vale-compras) |
| RF-FINAL01 — Avaliações de produtos | [documento](./docs/requisitos/RF-FINAL01-avaliacoes-produtos.md) | [/avaliacoes](https://weblue-rho.vercel.app/avaliacoes) |
| RF-FINAL02 — Favoritos | [documento](./docs/requisitos/RF-FINAL02-favoritos.md) | [/favoritos](https://weblue-rho.vercel.app/favoritos) |

API: [swagger.json](./docs/api/swagger.json).

## Funcionalidades

### Loja e conta do cliente

- Catálogo público de produtos ativos.
- Carrinho persistido no navegador e checkout para clientes autenticados.
- Criação de pedidos, registro de itens e atualização transacional do estoque.
- Histórico de pedidos acessível somente pela conta autenticada, com alteração de endereço e cancelamento (RF-006).
- Cupons de desconto no carrinho e no checkout (RF-007).
- Vale-presente: compra, geração automática em compras acima de R$ 299,90 e uso como pagamento (RF-008).
- Avaliações de produtos com nota de 1 a 5 e comentário (RF-FINAL01).
- Lista de favoritos com observação (RF-FINAL02).
- Cadastro com validação de nome, e-mail, CPF, telefone, senha e aceite dos termos.
- Login, perfil, atualização de dados e logout com tokens JWT.
- Limitação de tentativas e revogação de tokens persistidas no MySQL e compartilhadas entre instâncias.
- Recuperação de senha por link enviado por SMTP. O token expira em 15 minutos, é armazenado no banco somente como hash, só pode ser usado uma vez e novas solicitações invalidam o token anterior.

### Administração

- Login administrativo separado da autenticação de clientes.
- Cadastro, consulta, atualização e desativação de produtos.
- Envio de imagem de produto.
- Consulta de pedidos, estoque e relatórios de vendas e produtos.
- Rotas administrativas protegidas por token de administrador.

## Tecnologias

- **Backend:** Python, FastAPI, Pydantic e SQLAlchemy.
- **Banco de dados:** MySQL com PyMySQL (padrão local) ou PostgreSQL/Neon com psycopg, quando `DATABASE_URL` estiver definida.
- **Autenticação:** JWT e hashes de senha com pwdlib/Argon2.
- **Frontend:** HTML, CSS e JavaScript sem framework.
- **Deploy:** Vercel com Neon (produção atual); há também configuração para Railway em [railway.json](./railway.json).
- **Testes:** pytest, FastAPI TestClient e SQLite em memória.

## Requisitos

- Python compatível com as versões das dependências em [requirements.txt](./requirements.txt).
- MySQL acessível localmente ou em um provedor.
- Git para clonar o repositório.
- Para envio de recuperação de senha: uma conta/serviço SMTP com TLS implícito na porta configurada.

## Executar localmente no Windows

### 1. Clonar e preparar o ambiente

No PowerShell:

```powershell
git clone https://github.com/gentilclara65-hub/WeBlue.git
cd WeBlue
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Se a política do PowerShell impedir a ativação do ambiente virtual, execute os comandos usando diretamente `.\.venv\Scripts\python.exe`.

### 2. Preparar o MySQL

Crie um usuário e banco MySQL com permissões para criar e modificar tabelas.

O script [001_criar_tabela_clientes.sql](./database/ddl/001_criar_tabela_clientes.sql) cria o banco `weblue` e a tabela inicial de clientes. Execute-o no MySQL antes de iniciar a aplicação, por exemplo, pelo MySQL Workbench ou cliente MySQL.

As tabelas são gerenciadas pelo Alembic. Aplique as migrações após configurar o arquivo `.env`, conforme a etapa 4.

A migração inicial cria tabelas ausentes sem alterar as existentes; a segunda cria o armazenamento compartilhado de tentativas de login e tokens revogados; a terceira adiciona a coluna `subcategoria` em `produtos` (somente se ela ainda não existir); as seguintes cobrem cupons, endereço do pedido, vales-presente (006) e o pagamento do pedido com vale (007), sempre de forma aditiva e condicional. Para mudanças futuras, crie uma nova revisão Alembic e aplique-a antes de iniciar as instâncias da aplicação.

### 3. Configurar variáveis de ambiente

Crie um arquivo `.env` na raiz do repositório. Ele é ignorado pelo Git; não inclua credenciais ou segredos no README, em commits ou em chamados.

```dotenv
DB_USER=seu_usuario_mysql
DB_PASSWORD=sua_senha_mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=weblue

JWT_SECRET_KEY=gere_um_segredo_aleatorio_forte
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30

# Necessário para enviar links de recuperação de senha
SMTP_HOST=
SMTP_PORT=465
SMTP_USERNAME=
SMTP_PASSWORD=
SMTP_FROM_EMAIL=
FRONTEND_BASE_URL=http://localhost:8000
```

`JWT_SECRET_KEY` é obrigatório para iniciar a aplicação. Use um segredo JWT aleatório e exclusivo para cada ambiente.

Para usar o MySQL local, preencha as variáveis `DB_*`. Para usar um PostgreSQL hospedado (por exemplo, Neon), defina `DATABASE_URL` com a URL de conexão do provedor; quando ela existe, tem prioridade e as variáveis `DB_*` são ignoradas. URLs `postgres://` e `postgresql://` são convertidas automaticamente para o driver psycopg.

```dotenv
# Opcional: substitui as variáveis DB_* acima
DATABASE_URL=postgresql://usuario:senha@host/banco?sslmode=require
```

As variáveis SMTP são opcionais para iniciar o serviço, mas necessárias para recuperar senhas. `SMTP_USERNAME` e `SMTP_PASSWORD` devem ser preenchidos em conjunto. `FRONTEND_BASE_URL` deve ser a origem onde a página `/recuperar-senha` está hospedada; em produção, use HTTPS. Sem SMTP válido, solicitações de recuperação retornam `503 Service Unavailable`.

### 4. Aplicar migrações

Na raiz do repositório, com o `.env` configurado e o MySQL acessível:

```powershell
python -m alembic -c src/backend/alembic.ini upgrade head
```

O Railway executa esse comando uma vez no estágio de pré-deploy, antes de iniciar as instâncias da API.

### 5. Iniciar a aplicação

Na raiz do repositório:

```powershell
python -m uvicorn backend.app.main:app --app-dir src --reload
```

A aplicação atende em `http://localhost:8000`. Ela serve tanto a API quanto o frontend.

Páginas e recursos úteis:

- Loja: http://localhost:8000/
- Documentação interativa da API: http://localhost:8000/docs
- Documentação alternativa: http://localhost:8000/redoc
- Saúde da aplicação: http://localhost:8000/health
- Saúde do banco: http://localhost:8000/health/database

O CORS também contém origens de desenvolvimento para Live Server e uma origem Railway definida no código; ajuste a configuração para o domínio efetivamente usado antes de publicar o frontend/API separadamente.

## Principais rotas da API

Todas as rotas abaixo são prefixadas por `/api`.

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| `POST` | `/clientes` | Público | Cadastrar cliente |
| `POST` | `/auth/login` | Público | Login do cliente |
| `POST` | `/auth/refresh` | Refresh token | Renovar tokens do cliente |
| `POST` | `/auth/logout` | Público | Revogar tokens enviados |
| `POST` | `/auth/solicitar-recuperacao` | Público | Solicitar link de recuperação |
| `POST` | `/auth/redefinir-senha` | Público | Redefinir senha com token |
| `GET` / `PUT` | `/perfil` | Cliente autenticado | Consultar/atualizar perfil |
| `GET` | `/produtos/catalogo` | Público | Listar catálogo ativo |
| `GET` | `/produtos/catalogo/{produto_id}` | Público | Detalhes de um produto ativo |
| `POST` / `GET` | `/produtos` | Administrador | Cadastrar/listar produtos |
| `GET` / `PUT` / `DELETE` | `/produtos/{produto_id}` | Administrador | Consultar/alterar/desativar produto |
| `POST` | `/produtos/{produto_id}/imagem` | Administrador | Enviar imagem de produto |
| `POST` | `/pedidos/checkout` | Cliente autenticado | Finalizar compra |
| `GET` | `/pedidos/me` | Cliente autenticado | Consultar o próprio histórico |
| `GET` / `PUT` / `DELETE` | `/pedidos/{pedido_id}` | Cliente autenticado (dono) | Detalhar, alterar endereço ou cancelar pedido (RF-006) |
| `GET` | `/cupons` | Público (`?incluir_inativos=true`: administrador) | Listar cupons ativos (RF-007) |
| `POST` | `/cupons/validar` | Público | Validar cupom e calcular desconto (RF-007) |
| `POST` | `/cupons` | Administrador | Cadastrar cupom (RF-007) |
| `GET` / `PUT` / `DELETE` | `/cupons/{cupom_id}` | Administrador | Detalhar, alterar ou excluir cupom (RF-007) |
| `POST` / `GET` | `/vales-presente` | Cliente autenticado | Comprar e listar os próprios vales (RF-008). Compras acima de R$ 299,90 no checkout geram automaticamente um vale de R$ 149,90 (90 dias, código `VALE-` + 8 caracteres sem O e I) |
| `GET` / `PUT` / `DELETE` | `/vales-presente/{vale_id}` | Cliente autenticado (dono) | Detalhar, alterar destinatário ou cancelar vale (RF-008) |
| `GET` | `/pedidos` | Administrador | Consultar pedidos |
| `GET` | `/pedidos/estoque` | Administrador | Consultar estoque |
| `GET` | `/pedidos/relatorios/vendas` | Administrador | Resumo de vendas |
| `GET` | `/pedidos/relatorios/produtos` | Administrador | Produtos mais vendidos |
| `POST` | `/admin/auth/login` | Público | Login administrativo |
| `POST` | `/admin/auth/refresh` | Refresh token admin | Renovar tokens administrativos |
| `POST` | `/admin/auth/logout` | Público | Revogar tokens administrativos |

Rotas protegidas recebem o access token no cabeçalho:

```text
Authorization: Bearer <access_token>
```

O endpoint de cadastro administrativo não é público. Cadastre administradores por um processo controlado no banco; nunca disponibilize uma rota aberta para criação de contas administrativas.

## Exemplos com curl (RF-006, RF-007 e RF-008)

A especificação completa está em [docs/api/swagger.json](./docs/api/swagger.json) (OpenAPI 3.0). Os exemplos usam a URL publicada; troque por `http://localhost:8000` para testar localmente.

```bash
API=https://weblue-rho.vercel.app/api

# Login do cliente (guarde o access_token)
curl -s -X POST $API/auth/login -H "Content-Type: application/json"   -d '{"email":"seu@email.com","senha":"SuaSenha@123"}'
TOKEN=<access_token>

# RF-006: checkout (Create), histórico (Read), alterar endereço (Update) e cancelar (Delete)
curl -s -X POST $API/pedidos/checkout -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json"   -d '{"itens":[{"produto_id":1,"quantidade":1}],"metodo_pagamento":"PIX","endereco":"Rua das Flores, 123 - Brasília/DF"}'
curl -s $API/pedidos/me -H "Authorization: Bearer $TOKEN"
curl -s -X PUT $API/pedidos/1 -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json"   -d '{"endereco":"Av. Central, 500 - Taguatinga/DF"}'
curl -s -X DELETE $API/pedidos/1 -H "Authorization: Bearer $TOKEN" -o /dev/null -w "%{http_code}
"   # 204

# RF-007: validar cupom (público) e CRUD de cupons (token de administrador)
curl -s -X POST $API/cupons/validar -H "Content-Type: application/json" -d '{"codigo":"NATAL20","itens":[{"produto_id":1,"quantidade":2}]}'
curl -s -X POST $API/cupons -H "Authorization: Bearer $ADMIN_TOKEN" -H "Content-Type: application/json"   -d '{"codigo":"VERAO15","tipo":"percentual","valor":15,"minimo":100,"limite":50,"ativo":true}'
curl -s "$API/cupons?incluir_inativos=true" -H "Authorization: Bearer $ADMIN_TOKEN"
curl -s -X PUT $API/cupons/11 -H "Authorization: Bearer $ADMIN_TOKEN" -H "Content-Type: application/json"   -d '{"codigo":"VERAO15","tipo":"percentual","valor":10,"minimo":100,"limite":50,"ativo":false}'
curl -s -X DELETE $API/cupons/11 -H "Authorization: Bearer $ADMIN_TOKEN" -o /dev/null -w "%{http_code}
"  # 204

# RF-008: comprar, listar, alterar destinatário e cancelar vale-presente
curl -s -X POST $API/vales-presente -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json"   -d '{"valor":150,"nome_destinatario":"Ana Souza","email_destinatario":"ana@exemplo.com","mensagem":"Feliz aniversário!","metodo_pagamento":"PIX"}'
curl -s $API/vales-presente -H "Authorization: Bearer $TOKEN"
curl -s -X PUT $API/vales-presente/1 -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json"   -d '{"nome_destinatario":"Beatriz Lima","email_destinatario":"beatriz@exemplo.com","mensagem":"Com carinho"}'
curl -s -X DELETE $API/vales-presente/1 -H "Authorization: Bearer $TOKEN" -o /dev/null -w "%{http_code}
"  # 204
```

## Exemplos com curl (RF-FINAL01 e RF-FINAL02)

```bash
API=https://weblue-rho.vercel.app/api
TOKEN="<access_token do login>"

# RF-FINAL01: avaliações (Create, Read, Update, Delete)
curl -s -X POST $API/avaliacoes -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json"   -d '{"produto_id":9,"nota":5,"comentario":"Textura leve e absorve rápido."}'
curl -s $API/avaliacoes -H "Authorization: Bearer $TOKEN"
curl -s -X PUT $API/avaliacoes/1 -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json"   -d '{"nota":3,"comentario":"Mudei de ideia."}'
curl -s -X DELETE $API/avaliacoes/1 -H "Authorization: Bearer $TOKEN"
curl -s $API/avaliacoes/produto/9   # público: avaliações e média do produto

# RF-FINAL02: favoritos (Create, Read, Update, Delete)
curl -s -X POST $API/favoritos -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json"   -d '{"produto_id":6,"observacao":"Presente de aniversário"}'
curl -s $API/favoritos -H "Authorization: Bearer $TOKEN"
curl -s -X PUT $API/favoritos/1 -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json"   -d '{"observacao":"Comprar no mês que vem"}'
curl -s -X DELETE $API/favoritos/1 -H "Authorization: Bearer $TOKEN"
```

Telas: `/avaliacoes` e `/favoritos`. Documentação: `docs/requisitos/RF-FINAL01-avaliacoes-produtos.md` e `RF-FINAL02-favoritos.md`.

## Checkout, estoque e pagamento

O checkout consolida quantidades repetidas do mesmo produto, bloqueia as linhas de produto durante a transação e baixa o estoque com uma condição que impede saldo negativo. O pedido, seus itens e a atualização de estoque são confirmados juntos; falhas causam rollback. Os identificadores de pedido e itens são gerados pelo banco.

O fluxo atual usa `simular_pagamento`: não há gateway de pagamento integrado. Não envie números de cartão reais à aplicação. Antes de qualquer uso comercial, integre um provedor de pagamentos, trate confirmações/webhooks e revise os requisitos legais e de segurança aplicáveis.

## Testes

Execute a suíte a partir da raiz:

```powershell
python -m pytest -q
```

Os testes usam SQLite em memória e cobrem autenticação, recuperação de senha, autorização, checkout, cálculo de estoque e rollback. Eles não substituem testes de concorrência no MySQL nem o teste de entrega por um provedor SMTP real.

## Deploy na Vercel com Neon (produção atual)

A versão publicada roda na Vercel, com banco PostgreSQL no Neon.

- [index.py](./index.py) é o ponto de entrada da Vercel e apenas importa `backend.app.main:app`.
- [vercel.json](./vercel.json) define o preset FastAPI e a região `gru1` (São Paulo); [.vercelignore](./.vercelignore) impede o envio de `.env`, `venv/` e `backup/`.
- Variáveis de ambiente na Vercel: `DATABASE_URL` (string **com pooling** do Neon) e `JWT_SECRET_KEY`. Para recuperação de senha, configure também as variáveis SMTP e `FRONTEND_BASE_URL`.
- As migrações devem ser aplicadas a partir da máquina local usando a string **direta** (sem pooling) do Neon:

```powershell
$env:DATABASE_URL = "<string direta do Neon>"
python -m alembic -c src/backend/alembic.ini upgrade head
```

Limitação conhecida: o sistema de arquivos da Vercel é somente leitura, então o envio de imagens pelo painel administrativo não é persistido. Use URLs de imagem externas ou integre um armazenamento de objetos.

## Deploy no Railway

O arquivo [railway.json](./railway.json) configura o comando de inicialização, `/health` como health check e o builder Railpack.

Configure no Railway as variáveis do banco e JWT listadas acima e, se for usar recuperação de senha, também as variáveis SMTP com a URL HTTPS pública. O banco (MySQL ou PostgreSQL via `DATABASE_URL`) deve estar provisionado e acessível pelo serviço.

As migrações funcionam tanto em MySQL quanto em PostgreSQL: no MySQL o esquema usa `BIGINT UNSIGNED` e `ENUM`; nos demais bancos, os tipos padrão equivalentes.

As migrações são aplicadas uma vez no estágio `preDeployCommand` do [railway.json](./railway.json), evitando que cada réplica tente migrar o banco.

O projeto ainda não inclui gateway de pagamento; faça essa integração e validação antes de considerar o deploy adequado para transações reais.

## Estrutura do repositório

```text
database/
  ddl/                 Script inicial do banco
  produtos_backup.sql  Dump da tabela de produtos
  seeds/               Instruções/dados iniciais

docs/
  api/                 Documentação da API
  arquitetura/         Mapeamento da arquitetura (unidades, modelo de dados, contratos)
  evidencias/          Evidências dos requisitos
  requisitos/          Especificações funcionais
  testes/              Planos e resultados de testes

src/
  backend/
    app/
      models/          Modelos SQLAlchemy
      routers/         Rotas FastAPI
      schemas/         Validação de entrada e saída
      services/        Segurança e serviços de aplicação
    migrations/        Migrações Alembic
    tests/             Testes automatizados

  frontend/
    css/               Estilos
    img/               Imagens
    js/                Lógica do navegador
    *.html             Páginas da loja e administração

index.py               Ponto de entrada da Vercel
vercel.json            Configuração do deploy na Vercel
railway.json           Configuração do deploy no Railway
```

## Documentação relacionada

- [Especificação de recuperação de senha (RF-003)](./docs/requisitos/RF-003-recuperacao-senha.md)
- [Testes de recuperação de senha (RF-003)](./docs/testes/RF-003-testes.md)
- [Documentação do backend de vendas](./src/README.md)
- [Script inicial do banco](./database/ddl/001_criar_tabela_clientes.sql)
- [Mapa da arquitetura](./docs/arquitetura/architecture_index.md)

## Repositório e equipe

Repositório oficial: [gentilclara65-hub/WeBlue](https://github.com/gentilclara65-hub/WeBlue)

Este repositório reúne todo o histórico do projeto: a primeira versão do projeto e a versão completa que estava em [gentilclara65-hub/WeBlue-Completo](https://github.com/gentilclara65-hub/WeBlue-Completo).

Equipe (pelo histórico de commits):

- Clara Gentil Cavalcante
- Matheus David
