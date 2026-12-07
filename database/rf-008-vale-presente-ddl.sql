-- ============================================================
-- RF-008 — Vale-presente
-- Banco: PostgreSQL (Neon)
--
-- Equivalente à migração Alembic 006_vales_endereco.
-- Em produção aplique as migrações:
--   python -m alembic -c src/backend/alembic.ini upgrade head
-- Depende da tabela clientes (RF-001).
-- ============================================================

CREATE TABLE IF NOT EXISTS vales_presente (
    id                 BIGSERIAL      PRIMARY KEY,
    codigo             VARCHAR(20)    NOT NULL,
    cliente_id         BIGINT         NOT NULL,
    pedido_id          BIGINT,
    valor              NUMERIC(10, 2) NOT NULL,
    saldo              NUMERIC(10, 2) NOT NULL,
    nome_destinatario  VARCHAR(120)   NOT NULL,
    email_destinatario VARCHAR(254)   NOT NULL,
    mensagem           VARCHAR(300),
    metodo_pagamento   VARCHAR(20)    NOT NULL,
    status             VARCHAR(20)    NOT NULL DEFAULT 'ATIVO',
    validade           DATE           NOT NULL,
    criado_em          TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em      TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_vales_presente_codigo UNIQUE (codigo),
    CONSTRAINT fk_vales_presente_cliente
        FOREIGN KEY (cliente_id) REFERENCES clientes (id),
    CONSTRAINT fk_vales_presente_pedido
        FOREIGN KEY (pedido_id) REFERENCES pedidos (id),
    CONSTRAINT ck_vales_presente_valor
        CHECK (valor >= 25 AND valor <= 1000),
    CONSTRAINT ck_vales_presente_saldo
        CHECK (saldo >= 0 AND saldo <= valor),
    CONSTRAINT ck_vales_presente_status
        CHECK (status IN ('ATIVO', 'USADO', 'EXPIRADO'))
);

-- "Meus vales": consulta por cliente.
CREATE INDEX IF NOT EXISTS ix_vales_presente_cliente_id
    ON vales_presente (cliente_id);

CREATE INDEX IF NOT EXISTS ix_vales_presente_pedido_id
    ON vales_presente (pedido_id);

-- Pagamento do pedido com vale-presente (migração 007).
ALTER TABLE pedidos ADD COLUMN IF NOT EXISTS vale_codigo VARCHAR(20);
ALTER TABLE pedidos ADD COLUMN IF NOT EXISTS valor_vale NUMERIC(10, 2);
