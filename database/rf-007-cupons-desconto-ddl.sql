-- ============================================================
-- RF-007 — Cupons de desconto
-- Banco: PostgreSQL (Neon)
--
-- Equivalente à migração Alembic 005_cupons.
-- Em produção aplique as migrações:
--   python -m alembic -c src/backend/alembic.ini upgrade head
-- ============================================================

CREATE TABLE IF NOT EXISTS cupons (
    id            BIGSERIAL      PRIMARY KEY,
    codigo        VARCHAR(40)    NOT NULL,
    tipo          VARCHAR(20)    NOT NULL,
    valor         NUMERIC(10, 2) NOT NULL,
    minimo        NUMERIC(10, 2) NOT NULL DEFAULT 0,
    limite        NUMERIC(10, 2),
    ativo         BOOLEAN        NOT NULL DEFAULT TRUE,
    criado_em     TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_cupons_codigo UNIQUE (codigo),
    CONSTRAINT ck_cupons_tipo CHECK (tipo IN ('percentual', 'fixo')),
    CONSTRAINT ck_cupons_valor CHECK (valor > 0),
    CONSTRAINT ck_cupons_minimo CHECK (minimo >= 0),
    CONSTRAINT ck_cupons_limite CHECK (limite IS NULL OR limite > 0),
    CONSTRAINT ck_cupons_percentual CHECK (tipo <> 'percentual' OR valor <= 100)
);

-- A página pública lista somente os cupons ativos.
CREATE INDEX IF NOT EXISTS ix_cupons_ativo ON cupons (ativo);

-- Cupons iniciais da loja.
INSERT INTO cupons (codigo, tipo, valor, minimo, limite) VALUES
    ('INAUGURA10', 'percentual', 10.00, 100.00, 25.00),
    ('INAUGURA15', 'percentual', 15.00, 200.00, 40.00),
    ('BEMVINDA10', 'percentual', 10.00, 120.00, 25.00),
    ('CUIDESE12',  'percentual', 12.00, 150.00, 30.00),
    ('BELEZA15',   'percentual', 15.00, 250.00, 45.00),
    ('MIMO20',     'fixo',       20.00, 150.00, NULL),
    ('ROTINA10',   'percentual', 10.00, 100.00, 20.00),
    ('KIT15',      'percentual', 15.00, 180.00, 35.00),
    ('WEBLUE25',   'fixo',       25.00, 250.00, NULL),
    ('SUPER10',    'percentual', 10.00,  80.00, 15.00)
ON CONFLICT (codigo) DO NOTHING;
