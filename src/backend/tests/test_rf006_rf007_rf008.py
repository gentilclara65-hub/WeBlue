# ============================================================
# TESTES DO CRUD DE PEDIDOS (RF-006), CUPONS (RF-007)
# E VALE-PRESENTE (RF-008)
# ============================================================

import re
from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import api_router
from app.database import Base, get_database
from app.models.administrador import Administrador
from app.models.cliente import Cliente
from app.models.cupom import Cupom
from app.models.pedido import Pedido, StatusPedido
from app.models.produto import Produto
from app.models.vale_presente import ValePresente
from app.services.admin_security import criar_hash_senha_admin, criar_token_admin
from app.services.security import criar_token_acesso

# VALE- seguido de 8 caracteres; nunca as letras O e I.
CODIGO_VALE = re.compile(r"VALE-[A-HJ-NP-Z2-9]{8}")

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
SessionTeste = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session = SessionTeste()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def api():
    app = FastAPI()
    app.include_router(api_router)

    def banco_de_teste():
        session = SessionTeste()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_database] = banco_de_teste
    with TestClient(app, raise_server_exceptions=False) as cliente_http:
        yield cliente_http


def criar_cliente(db, cliente_id=1, email="cliente@weblue.com", cpf="12345678901"):
    cliente = Cliente(
        id=cliente_id,
        nome_completo="Cliente Weblue",
        email=email,
        cpf=cpf,
        telefone="11977778888",
        senha_hash="hash-de-teste",
        status="ATIVA",
        aceitou_termos_em=datetime.now(),
    )
    db.add(cliente)
    db.commit()
    return {"Authorization": f"Bearer {criar_token_acesso(cliente.id)}"}


def criar_admin(db):
    admin = Administrador(
        id=1,
        nome="Admin",
        email="admin@weblue.com",
        senha_hash=criar_hash_senha_admin("SenhaAdmin123"),
        ativo=True,
    )
    db.add(admin)
    db.commit()
    return {"Authorization": f"Bearer {criar_token_admin(admin.id)}"}


def criar_produto(db, estoque=5, preco="100.00"):
    produto = Produto(
        id=101,
        nome="Sérum Facial",
        descricao="Sérum de vitamina C.",
        preco=Decimal(preco),
        estoque=estoque,
        categoria="Skincare",
        marca="Weblue",
        imagem_url=None,
        status="ATIVO",
    )
    db.add(produto)
    db.commit()
    return produto


def comprar(api, headers, quantidade=2, cupom=None):
    return api.post(
        "/api/pedidos/checkout",
        headers=headers,
        json={
            "endereco": "Rua das Flores, 10 - Brasília/DF",
            "metodo_pagamento": "PIX",
            "cupom_codigo": cupom,
            "itens": [{"produto_id": 101, "quantidade": quantidade}],
        },
    )


# ============================================================
# RF-006 — PEDIDOS
# ============================================================

def test_rf006_crud_completo_do_pedido(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=5)

    criado = comprar(api, headers, quantidade=2)
    assert criado.status_code == 201
    pedido_id = criado.json()["pedido"]["id"]

    detalhe = api.get(f"/api/pedidos/{pedido_id}", headers=headers)
    assert detalhe.status_code == 200
    assert detalhe.json()["endereco"] == "Rua das Flores, 10 - Brasília/DF"
    assert detalhe.json()["pode_alterar"] is True

    alterado = api.put(
        f"/api/pedidos/{pedido_id}",
        headers=headers,
        json={"endereco": "  Av. Central,   200 - Taguatinga/DF "},
    )
    assert alterado.status_code == 200
    assert alterado.json()["pedido"]["endereco"] == "Av. Central, 200 - Taguatinga/DF"

    lista = api.get("/api/pedidos/me", headers=headers).json()
    assert lista["pedidos"][0]["endereco"] == "Av. Central, 200 - Taguatinga/DF"

    excluido = api.delete(f"/api/pedidos/{pedido_id}", headers=headers)
    assert excluido.status_code == 204
    assert excluido.content == b""

    db.expire_all()
    assert db.get(Pedido, pedido_id) is None
    assert db.get(Produto, 101).estoque == 5  # estoque devolvido
    assert api.get(f"/api/pedidos/{pedido_id}", headers=headers).status_code == 404


def test_rf006_pedido_de_outro_cliente_responde_404(db, api):
    dono = criar_cliente(db)
    intruso = criar_cliente(db, cliente_id=2, email="outro@weblue.com", cpf="98765432100")
    criar_produto(db)

    pedido_id = comprar(api, dono, quantidade=1).json()["pedido"]["id"]

    assert api.get(f"/api/pedidos/{pedido_id}", headers=intruso).status_code == 404
    assert api.put(
        f"/api/pedidos/{pedido_id}",
        headers=intruso,
        json={"endereco": "Endereço invasor"},
    ).status_code == 404
    assert api.delete(f"/api/pedidos/{pedido_id}", headers=intruso).status_code == 404
    assert api.get(f"/api/pedidos/{pedido_id}").status_code == 401


def test_rf006_pedido_enviado_nao_pode_ser_alterado(db, api):
    headers = criar_cliente(db)
    criar_produto(db)
    pedido_id = comprar(api, headers, quantidade=1).json()["pedido"]["id"]

    pedido = db.get(Pedido, pedido_id)
    pedido.status = StatusPedido.ENVIADO
    db.commit()

    put = api.put(f"/api/pedidos/{pedido_id}", headers=headers, json={"endereco": "Rua Nova, 1"})
    assert put.status_code == 400
    assert api.delete(f"/api/pedidos/{pedido_id}", headers=headers).status_code == 400


def test_rf006_endereco_invalido_responde_422(db, api):
    headers = criar_cliente(db)
    criar_produto(db)
    pedido_id = comprar(api, headers, quantidade=1).json()["pedido"]["id"]

    resposta = api.put(f"/api/pedidos/{pedido_id}", headers=headers, json={"endereco": "  "})
    assert resposta.status_code == 422


# ============================================================
# RF-007 — CUPONS
# ============================================================

CUPOM = {
    "codigo": "natal20",
    "tipo": "percentual",
    "valor": 20,
    "minimo": 100,
    "limite": 50,
    "ativo": True,
}


def test_rf007_crud_completo_do_cupom(db, api):
    admin = criar_admin(db)

    criado = api.post("/api/cupons", headers=admin, json=CUPOM)
    assert criado.status_code == 201
    cupom = criado.json()["cupom"]
    assert cupom["codigo"] == "NATAL20"
    assert cupom["descricao"] == "20% de desconto"

    publico = api.get("/api/cupons").json()
    assert [c["codigo"] for c in publico["cupons"]] == ["NATAL20"]

    detalhe = api.get(f"/api/cupons/{cupom['id']}", headers=admin)
    assert detalhe.status_code == 200

    alterado = api.put(
        f"/api/cupons/{cupom['id']}",
        headers=admin,
        json={**CUPOM, "valor": 25, "ativo": False},
    )
    assert alterado.status_code == 200
    assert alterado.json()["cupom"]["valor"] == 25.0

    # Cupom inativo some da lista pública, mas aparece para o admin.
    assert api.get("/api/cupons").json()["total"] == 0
    todos = api.get("/api/cupons?incluir_inativos=true", headers=admin).json()
    assert todos["total"] == 1

    excluido = api.delete(f"/api/cupons/{cupom['id']}", headers=admin)
    assert excluido.status_code == 204

    db.expire_all()
    assert db.get(Cupom, cupom["id"]) is None
    assert api.get(f"/api/cupons/{cupom['id']}", headers=admin).status_code == 404


def test_rf007_validacoes_e_permissoes(db, api):
    admin = criar_admin(db)

    assert api.post("/api/cupons", json=CUPOM).status_code == 401
    assert api.get("/api/cupons?incluir_inativos=true").status_code == 401

    assert api.post("/api/cupons", headers=admin, json=CUPOM).status_code == 201
    duplicado = api.post("/api/cupons", headers=admin, json=CUPOM)
    assert duplicado.status_code == 400
    assert duplicado.json()["detail"] == "Já existe um cupom com este código."

    assert api.post(
        "/api/cupons",
        headers=admin,
        json={**CUPOM, "codigo": "MUITO", "valor": 150},
    ).status_code == 422
    assert api.post(
        "/api/cupons",
        headers=admin,
        json={**CUPOM, "codigo": "com espaco"},
    ).status_code == 422
    assert api.put("/api/cupons/999", headers=admin, json=CUPOM).status_code == 404
    assert api.delete("/api/cupons/999", headers=admin).status_code == 404


def test_rf007_checkout_usa_cupom_do_banco(db, api):
    admin = criar_admin(db)
    headers = criar_cliente(db)
    criar_produto(db, estoque=5, preco="100.00")

    api.post("/api/cupons", headers=admin, json=CUPOM)

    compra = comprar(api, headers, quantidade=2, cupom="NATAL20")
    assert compra.status_code == 201
    pedido = compra.json()["pedido"]
    assert pedido["valor_desconto"] == "40.00"
    assert pedido["valor_total"] == "160.00"

    assert comprar(api, headers, quantidade=1, cupom="NAOEXISTE").status_code == 400


# ============================================================
# RF-008 — VALE-PRESENTE
# ============================================================

VALE = {
    "valor": 150,
    "nome_destinatario": "Ana Souza",
    "email_destinatario": "ANA@exemplo.com",
    "mensagem": "Feliz aniversário!",
    "metodo_pagamento": "pix",
}


def test_rf008_crud_completo_do_vale(db, api):
    headers = criar_cliente(db)

    criado = api.post("/api/vales-presente", headers=headers, json=VALE)
    assert criado.status_code == 201
    vale = criado.json()["vale"]
    assert CODIGO_VALE.fullmatch(vale["codigo"])
    assert vale["saldo"] == "150.00"
    assert vale["email_destinatario"] == "ana@exemplo.com"
    assert vale["metodo_pagamento"] == "PIX"

    lista = api.get("/api/vales-presente", headers=headers).json()
    assert lista["total"] == 1

    assert api.get(f"/api/vales-presente/{vale['id']}", headers=headers).status_code == 200

    alterado = api.put(
        f"/api/vales-presente/{vale['id']}",
        headers=headers,
        json={
            "nome_destinatario": "Bia Lima",
            "email_destinatario": "bia@exemplo.com",
            "mensagem": None,
        },
    )
    assert alterado.status_code == 200
    assert alterado.json()["vale"]["nome_destinatario"] == "Bia Lima"
    assert alterado.json()["vale"]["valor"] == "150.00"  # valor não muda

    excluido = api.delete(f"/api/vales-presente/{vale['id']}", headers=headers)
    assert excluido.status_code == 204

    db.expire_all()
    assert db.get(ValePresente, vale["id"]) is None


def test_rf008_validacoes_e_isolamento(db, api):
    dono = criar_cliente(db)
    intruso = criar_cliente(db, cliente_id=2, email="outro@weblue.com", cpf="98765432100")

    assert api.post("/api/vales-presente", json=VALE).status_code == 401
    assert api.post("/api/vales-presente", headers=dono, json={**VALE, "valor": 10}).status_code == 422
    assert api.post(
        "/api/vales-presente",
        headers=dono,
        json={**VALE, "email_destinatario": "email-invalido"},
    ).status_code == 422

    vale_id = api.post("/api/vales-presente", headers=dono, json=VALE).json()["vale"]["id"]

    assert api.get(f"/api/vales-presente/{vale_id}", headers=intruso).status_code == 404
    assert api.delete(f"/api/vales-presente/{vale_id}", headers=intruso).status_code == 404
    assert api.get("/api/vales-presente", headers=intruso).json()["total"] == 0

    # Vale parcialmente usado não pode ser alterado nem cancelado.
    vale = db.get(ValePresente, vale_id)
    vale.saldo = Decimal("50.00")
    db.commit()

    assert api.put(
        f"/api/vales-presente/{vale_id}",
        headers=dono,
        json={"nome_destinatario": "Outro", "email_destinatario": "o@exemplo.com"},
    ).status_code == 400
    assert api.delete(f"/api/vales-presente/{vale_id}", headers=dono).status_code == 400


# ============================================================
# RF-008 — VALE AUTOMÁTICO (compra acima de R$ 299,90)
# ============================================================

def test_rf008_compra_acima_de_299_90_gera_vale_automatico(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="100.00")

    resposta = comprar(api, headers, quantidade=4)  # R$ 400,00

    assert resposta.status_code == 201
    vale = resposta.json()["pedido"]["vale_gerado"]
    assert CODIGO_VALE.fullmatch(vale["codigo"])
    assert Decimal(vale["valor"]) == Decimal("149.90")
    assert vale["validade"] == (date.today() + timedelta(days=90)).isoformat()

    gravado = db.query(ValePresente).filter_by(codigo=vale["codigo"]).one()
    assert gravado.pedido_id == resposta.json()["pedido"]["id"]
    assert gravado.status == "ATIVO"
    assert Decimal(str(gravado.saldo)) == Decimal("149.90")

    # O cliente enxerga o vale na própria lista.
    lista = api.get("/api/vales-presente", headers=headers).json()
    assert vale["codigo"] in [v["codigo"] for v in lista["vales"]]


def test_rf008_limite_exato_de_299_90_nao_gera_vale(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="299.90")

    resposta = comprar(api, headers, quantidade=1)  # exatamente R$ 299,90

    assert resposta.status_code == 201
    assert resposta.json()["pedido"]["vale_gerado"] is None
    assert db.query(ValePresente).count() == 0


def test_rf008_um_centavo_acima_do_limite_gera_vale(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="299.91")

    resposta = comprar(api, headers, quantidade=1)

    assert resposta.json()["pedido"]["vale_gerado"] is not None


def test_rf008_compra_abaixo_do_limite_nao_gera_vale(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="100.00")

    resposta = comprar(api, headers, quantidade=2)  # R$ 200,00

    assert resposta.json()["pedido"]["vale_gerado"] is None
    assert db.query(ValePresente).count() == 0


def test_rf008_vale_considera_o_total_pago_depois_do_cupom(db, api):
    """R$ 330,00 sem cupom geraria vale; com NATAL20 o total cai abaixo
    de R$ 299,90 e o vale não é gerado."""

    admin = criar_admin(db)
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="165.00")
    api.post("/api/cupons", headers=admin, json=CUPOM)

    resposta = comprar(api, headers, quantidade=2, cupom="NATAL20")

    assert resposta.status_code == 201
    pedido = resposta.json()["pedido"]
    assert Decimal(pedido["valor_subtotal"]) == Decimal("330.00")
    assert Decimal(pedido["valor_total"]) <= Decimal("299.90")
    assert pedido["vale_gerado"] is None


def test_rf008_codigos_dos_vales_sao_unicos(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=20, preco="400.00")

    codigos = {
        comprar(api, headers, quantidade=1).json()["pedido"]["vale_gerado"]["codigo"]
        for _ in range(5)
    }

    assert len(codigos) == 5


def test_rf008_pedido_recusado_nao_gera_vale(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=1, preco="400.00")

    resposta = comprar(api, headers, quantidade=3)  # estoque insuficiente

    assert resposta.status_code == 400
    assert db.query(ValePresente).count() == 0


def test_rf008_vale_automatico_pertence_so_ao_cliente_da_compra(db, api):
    dono = criar_cliente(db)
    outro = criar_cliente(db, cliente_id=2, email="outro@weblue.com", cpf="98765432100")
    criar_produto(db, estoque=10, preco="400.00")

    vale = comprar(api, dono, quantidade=1).json()["pedido"]["vale_gerado"]

    lista_outro = api.get("/api/vales-presente", headers=outro).json()
    assert vale["codigo"] not in [v["codigo"] for v in lista_outro["vales"]]


def test_rf008_cancelar_pedido_cancela_o_vale_gerado(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="400.00")

    pedido = comprar(api, headers, quantidade=1).json()["pedido"]
    assert db.query(ValePresente).count() == 1

    resposta = api.delete(f"/api/pedidos/{pedido['id']}", headers=headers)

    assert resposta.status_code == 204
    assert db.query(ValePresente).count() == 0


def test_rf008_pedido_com_vale_ja_usado_nao_pode_ser_cancelado(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="400.00")

    pedido = comprar(api, headers, quantidade=1).json()["pedido"]
    vale = db.query(ValePresente).one()
    vale.saldo = Decimal("100.00")
    db.commit()

    resposta = api.delete(f"/api/pedidos/{pedido['id']}", headers=headers)

    assert resposta.status_code == 400
    assert db.query(ValePresente).count() == 1


# ============================================================
# RF-008 — VALE USADO COMO PAGAMENTO
# ============================================================
def comprar_com_vale(api, headers, codigo, quantidade=1):
    return api.post(
        "/api/pedidos/checkout",
        headers=headers,
        json={
            "endereco": "Rua das Flores, 10 - Brasília/DF",
            "metodo_pagamento": "PIX",
            "vale_codigo": codigo,
            "itens": [{"produto_id": 101, "quantidade": quantidade}],
        },
    )


def vale_de_400(db, api, headers):
    """Faz uma compra de R$ 400,00 e devolve o código do vale gerado."""
    resposta = comprar(api, headers, quantidade=1)
    assert resposta.status_code == 201
    return resposta.json()["pedido"]["vale_gerado"]["codigo"]


def test_rf008_vale_paga_a_compra_inteira_quando_o_saldo_cobre(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="400.00")
    codigo = vale_de_400(db, api, headers)
    produto = db.get(Produto, 101)
    produto.preco = Decimal("100.00")
    db.commit()

    resposta = comprar_com_vale(api, headers, codigo)

    assert resposta.status_code == 201
    pedido = resposta.json()["pedido"]
    assert pedido["vale_codigo"] == codigo
    assert Decimal(pedido["valor_vale"]) == Decimal("100.00")
    assert Decimal(pedido["valor_total"]) == Decimal("0.00")
    assert pedido["vale_gerado"] is None

    vale = db.query(ValePresente).filter_by(codigo=codigo).one()
    assert Decimal(str(vale.saldo)) == Decimal("49.90")
    assert vale.status == "ATIVO"


def test_rf008_vale_cobre_so_uma_parte_e_fica_usado(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="400.00")
    codigo = vale_de_400(db, api, headers)
    db.get(Produto, 101).preco = Decimal("200.00")
    db.commit()

    resposta = comprar_com_vale(api, headers, codigo)

    pedido = resposta.json()["pedido"]
    assert Decimal(pedido["valor_vale"]) == Decimal("149.90")
    assert Decimal(pedido["valor_total"]) == Decimal("50.10")
    vale = db.query(ValePresente).filter_by(codigo=codigo).one()
    assert Decimal(str(vale.saldo)) == Decimal("0.00")
    assert vale.status == "USADO"

    # Vale esgotado não pode ser usado de novo e não cria pedido.
    estoque = db.get(Produto, 101).estoque
    de_novo = comprar_com_vale(api, headers, codigo)
    assert de_novo.status_code == 400
    db.expire_all()
    assert db.get(Produto, 101).estoque == estoque


def test_rf008_vale_nao_vale_para_gerar_outro_vale(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="400.00")
    codigo = vale_de_400(db, api, headers)

    # Nova compra de R$ 400,00 paga com o vale: o cliente paga
    # R$ 250,10 em dinheiro, abaixo do limite, e não ganha vale.
    resposta = comprar_com_vale(api, headers, codigo)

    pedido = resposta.json()["pedido"]
    assert Decimal(pedido["valor_total"]) == Decimal("250.10")
    assert pedido["vale_gerado"] is None
    assert db.query(ValePresente).count() == 1


def test_rf008_vale_invalido_ou_expirado_e_recusado_sem_efeitos(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="400.00")
    codigo = vale_de_400(db, api, headers)
    estoque = db.get(Produto, 101).estoque

    inexistente = comprar_com_vale(api, headers, "VALE-ABCDEFGH")
    assert inexistente.status_code == 400

    vale = db.query(ValePresente).filter_by(codigo=codigo).one()
    vale.validade = date.today() - timedelta(days=1)
    db.commit()

    expirado = comprar_com_vale(api, headers, codigo)
    assert expirado.status_code == 400
    assert "expirado" in expirado.json()["detail"].lower()

    db.expire_all()
    assert db.get(Produto, 101).estoque == estoque
    assert Decimal(str(db.query(ValePresente).filter_by(codigo=codigo).one().saldo)) == Decimal("149.90")
    assert db.query(Pedido).count() == 1


def test_rf008_cancelar_pedido_devolve_o_saldo_ao_vale(db, api):
    headers = criar_cliente(db)
    criar_produto(db, estoque=10, preco="400.00")
    codigo = vale_de_400(db, api, headers)
    db.get(Produto, 101).preco = Decimal("200.00")
    db.commit()
    pedido = comprar_com_vale(api, headers, codigo).json()["pedido"]

    vale = db.query(ValePresente).filter_by(codigo=codigo).one()
    assert vale.status == "USADO"

    resposta = api.delete(f"/api/pedidos/{pedido['id']}", headers=headers)

    assert resposta.status_code == 204
    db.expire_all()
    vale = db.query(ValePresente).filter_by(codigo=codigo).one()
    assert Decimal(str(vale.saldo)) == Decimal("149.90")
    assert vale.status == "ATIVO"
