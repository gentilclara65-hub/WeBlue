-- ============================================================
-- RF-006 — Carrinho e checkout (pedidos)
-- Banco: PostgreSQL (Neon)
--
-- Equivalente às migrações Alembic 001, 004 e 005.
-- Em produção aplique as migrações:
--   python -m alembic -c src/backend/alembic.ini upgrade head
-- Este script serve para leitura/conferência e para criar o
-- esquema do zero em um banco PostgreSQL vazio.
-- Depende das tabelas clientes e produtos (RF-001 e RF-004).
--
-- Observação: as restrições CHECK e o ON DELETE CASCADE abaixo
-- reforçam no banco regras que a API já aplica (validação Pydantic
-- e exclusão dos itens pelo ORM ao cancelar o pedido).
-- ============================================================

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'statuspedido') THEN
        CREATE TYPE statuspedido AS ENUM (
            'PENDENTE', 'PAGO', 'EM_SEPARACAO', 'ENVIADO', 'ENTREGUE', 'CANCELADO'
        );
    END IF;
END $$;

CREATE TABLE IF NOT EXISTS pedidos (
    id                  BIGSERIAL      PRIMARY KEY,
    cliente_id          BIGINT         NOT NULL,
    status              statuspedido   NOT NULL DEFAULT 'PENDENTE',
    valor_total         NUMERIC(10, 2) NOT NULL,
    valor_subtotal      NUMERIC(10, 2),
    valor_desconto      NUMERIC(10, 2),
    cupom_codigo        VARCHAR(40),
    endereco            VARCHAR(250),
    metodo_pagamento    VARCHAR(20),
    quantidade_parcelas INTEGER        NOT NULL DEFAULT 1,
    criado_em           TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em       TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_pedidos_cliente
        FOREIGN KEY (cliente_id) REFERENCES clientes (id),
    CONSTRAINT ck_pedidos_valor_total
        CHECK (valor_total >= 0),
    CONSTRAINT ck_pedidos_desconto
        CHECK (valor_desconto IS NULL OR valor_desconto >= 0),
    CONSTRAINT ck_pedidos_parcelas
        CHECK (quantidade_parcelas BETWEEN 1 AND 6),
    CONSTRAINT ck_pedidos_metodo
        CHECK (metodo_pagamento IS NULL OR metodo_pagamento IN ('PIX', 'CARTAO')),
    CONSTRAINT ck_pedidos_endereco
        CHECK (endereco IS NULL OR char_length(endereco) >= 5)
);

CREATE TABLE IF NOT EXISTS itens_pedido (
    id             BIGSERIAL      PRIMARY KEY,
    pedido_id      BIGINT         NOT NULL,
    produto_id     BIGINT         NOT NULL,
    quantidade     INTEGER        NOT NULL,
    preco_unitario NUMERIC(10, 2) NOT NULL,
    subtotal       NUMERIC(10, 2) NOT NULL,

    CONSTRAINT fk_itens_pedido_pedido
        FOREIGN KEY (pedido_id) REFERENCES pedidos (id) ON DELETE CASCADE,
    CONSTRAINT fk_itens_pedido_produto
        FOREIGN KEY (produto_id) REFERENCES produtos (id),
    CONSTRAINT ck_itens_pedido_quantidade
        CHECK (quantidade > 0),
    CONSTRAINT ck_itens_pedido_valores
        CHECK (preco_unitario >= 0 AND subtotal >= 0)
);

-- Índices para as consultas mais frequentes:
-- "meus pedidos" (por cliente, mais recentes primeiro) e relatórios.
CREATE INDEX IF NOT EXISTS ix_pedidos_cliente_criado
    ON pedidos (cliente_id, criado_em DESC);

CREATE INDEX IF NOT EXISTS ix_pedidos_status
    ON pedidos (status);

CREATE INDEX IF NOT EXISTS ix_itens_pedido_pedido
    ON itens_pedido (pedido_id);

CREATE INDEX IF NOT EXISTS ix_itens_pedido_produto
    ON itens_pedido (produto_id);
