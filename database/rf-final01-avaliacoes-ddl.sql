-- ============================================================
-- RF-FINAL01 — Avaliações de produtos
-- Banco: PostgreSQL (Neon)
--
-- Equivalente à migração Alembic 008_avaliacoes_favoritos.
-- Em produção aplique as migrações:
--   python -m alembic -c src/backend/alembic.ini upgrade head
-- Depende das tabelas clientes (RF-001) e produtos (RF-004).
-- ============================================================

CREATE TABLE IF NOT EXISTS avaliacoes (
    id             BIGSERIAL     PRIMARY KEY,
    cliente_id     BIGINT        NOT NULL,
    produto_id     BIGINT        NOT NULL,
    nota           SMALLINT      NOT NULL,
    comentario     VARCHAR(500),
    criado_em      TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Cada cliente avalia um produto uma única vez.
    CONSTRAINT uq_avaliacoes_cliente_produto UNIQUE (cliente_id, produto_id),
    CONSTRAINT fk_avaliacoes_cliente
        FOREIGN KEY (cliente_id) REFERENCES clientes (id),
    CONSTRAINT fk_avaliacoes_produto
        FOREIGN KEY (produto_id) REFERENCES produtos (id),
    -- A nota vai de 1 a 5 estrelas.
    CONSTRAINT ck_avaliacoes_nota
        CHECK (nota >= 1 AND nota <= 5)
);

-- "Minhas avaliações": consulta por cliente.
CREATE INDEX IF NOT EXISTS ix_avaliacoes_cliente_id
    ON avaliacoes (cliente_id);

-- Avaliações e média de um produto.
CREATE INDEX IF NOT EXISTS ix_avaliacoes_produto_id
    ON avaliacoes (produto_id);
