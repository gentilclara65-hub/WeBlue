-- ============================================================
-- RF-FINAL02 — Favoritos
-- Banco: PostgreSQL (Neon)
--
-- Equivalente à migração Alembic 008_avaliacoes_favoritos.
-- Em produção aplique as migrações:
--   python -m alembic -c src/backend/alembic.ini upgrade head
-- Depende das tabelas clientes (RF-001) e produtos (RF-004).
-- ============================================================

CREATE TABLE IF NOT EXISTS favoritos (
    id             BIGSERIAL     PRIMARY KEY,
    cliente_id     BIGINT        NOT NULL,
    produto_id     BIGINT        NOT NULL,
    observacao     VARCHAR(200),
    criado_em      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Um produto aparece uma única vez na lista de cada cliente.
    CONSTRAINT uq_favoritos_cliente_produto UNIQUE (cliente_id, produto_id),
    CONSTRAINT fk_favoritos_cliente
        FOREIGN KEY (cliente_id) REFERENCES clientes (id),
    CONSTRAINT fk_favoritos_produto
        FOREIGN KEY (produto_id) REFERENCES produtos (id)
);

-- "Meus favoritos": consulta por cliente.
CREATE INDEX IF NOT EXISTS ix_favoritos_cliente_id
    ON favoritos (cliente_id);

CREATE INDEX IF NOT EXISTS ix_favoritos_produto_id
    ON favoritos (produto_id);
