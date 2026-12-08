# ============================================================
# TESTES DO CRUD DE AVALIAÇÕES (RF-FINAL01) E FAVORITOS (RF-FINAL02)
# ============================================================

from datetime import datetime
from decimal import Decimal

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import api_router
from app.database import Base, get_database
from app.models.avaliacao import Avaliacao
from app.models.cliente import Cliente
from app.models.favorito import Favorito
from app.models.produto import Produto
from app.services.security import criar_token_acesso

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
def api(db):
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


def criar_produto(db, produto_id=101, status="ATIVO"):
    produto = Produto(
        id=produto_id,
        nome=f"Produto {produto_id}",
        descricao="Produto de teste.",
        preco=Decimal("100.00"),
        estoque=5,
        categoria="Skincare",
        marca="Weblue",
        imagem_url=None,
        status=status,
    )
    db.add(produto)
    db.commit()
    return produto


# ============================================================
# RF-FINAL01 - AVALIAÇÕES
# ============================================================

def test_avaliacoes_crud_completo(api, db):
    headers = criar_cliente(db)
    criar_produto(db)

    # CREATE
    criado = api.post(
        "/api/avaliacoes",
        json={"produto_id": 101, "nota": 5, "comentario": "  Amei   o produto  "},
        headers=headers,
    )
    assert criado.status_code == 201
    avaliacao = criado.json()["avaliacao"]
    assert avaliacao["nota"] == 5
    assert avaliacao["comentario"] == "Amei o produto"
    avaliacao_id = avaliacao["id"]

    # READ - lista e detalhe
    lista = api.get("/api/avaliacoes", headers=headers)
    assert lista.status_code == 200
    assert lista.json()["total"] == 1
    assert lista.json()["avaliacoes"][0]["produto_nome"] == "Produto 101"

    detalhe = api.get(f"/api/avaliacoes/{avaliacao_id}", headers=headers)
    assert detalhe.status_code == 200
    assert detalhe.json()["nota"] == 5

    # UPDATE
    editado = api.put(
        f"/api/avaliacoes/{avaliacao_id}",
        json={"nota": 3, "comentario": "Era melhor"},
        headers=headers,
    )
    assert editado.status_code == 200
    assert editado.json()["avaliacao"]["nota"] == 3
    assert api.get(f"/api/avaliacoes/{avaliacao_id}", headers=headers).json()["comentario"] == "Era melhor"

    # DELETE
    assert api.delete(f"/api/avaliacoes/{avaliacao_id}", headers=headers).status_code == 204
    assert api.get(f"/api/avaliacoes/{avaliacao_id}", headers=headers).status_code == 404
    assert db.query(Avaliacao).count() == 0


@pytest.mark.parametrize("nota", [0, 6, -1])
def test_avaliacao_nota_fora_do_intervalo_retorna_422(api, db, nota):
    headers = criar_cliente(db)
    criar_produto(db)

    resposta = api.post(
        "/api/avaliacoes",
        json={"produto_id": 101, "nota": nota},
        headers=headers,
    )

    assert resposta.status_code == 422


def test_avaliacao_duplicada_retorna_400(api, db):
    headers = criar_cliente(db)
    criar_produto(db)
    corpo = {"produto_id": 101, "nota": 4}

    assert api.post("/api/avaliacoes", json=corpo, headers=headers).status_code == 201
    repetida = api.post("/api/avaliacoes", json=corpo, headers=headers)

    assert repetida.status_code == 400
    assert "já avaliou" in repetida.json()["detail"]


def test_avaliacao_de_produto_inexistente_ou_inativo_retorna_404(api, db):
    headers = criar_cliente(db)
    criar_produto(db, produto_id=102, status="INATIVO")

    assert api.post("/api/avaliacoes", json={"produto_id": 999, "nota": 4}, headers=headers).status_code == 404
    assert api.post("/api/avaliacoes", json={"produto_id": 102, "nota": 4}, headers=headers).status_code == 404


def test_avaliacoes_exigem_login(api, db):
    assert api.post("/api/avaliacoes", json={"produto_id": 1, "nota": 5}).status_code in (401, 403)
    assert api.get("/api/avaliacoes").status_code in (401, 403)
    assert api.put("/api/avaliacoes/1", json={"nota": 5}).status_code in (401, 403)
    assert api.delete("/api/avaliacoes/1").status_code in (401, 403)


def test_avaliacao_de_outro_cliente_retorna_404(api, db):
    dono = criar_cliente(db, 1, "dono@weblue.com", "11111111111")
    outro = criar_cliente(db, 2, "outro@weblue.com", "22222222222")
    criar_produto(db)

    avaliacao_id = api.post(
        "/api/avaliacoes",
        json={"produto_id": 101, "nota": 5},
        headers=dono,
    ).json()["avaliacao"]["id"]

    assert api.get(f"/api/avaliacoes/{avaliacao_id}", headers=outro).status_code == 404
    assert api.put(f"/api/avaliacoes/{avaliacao_id}", json={"nota": 1}, headers=outro).status_code == 404
    assert api.delete(f"/api/avaliacoes/{avaliacao_id}", headers=outro).status_code == 404
    assert db.get(Avaliacao, avaliacao_id).nota == 5


def test_avaliacoes_publicas_do_produto_com_media(api, db):
    um = criar_cliente(db, 1, "um@weblue.com", "11111111111")
    dois = criar_cliente(db, 2, "dois@weblue.com", "22222222222")
    criar_produto(db)

    api.post("/api/avaliacoes", json={"produto_id": 101, "nota": 5}, headers=um)
    api.post("/api/avaliacoes", json={"produto_id": 101, "nota": 4}, headers=dois)

    resposta = api.get("/api/avaliacoes/produto/101")

    assert resposta.status_code == 200
    assert resposta.json()["total"] == 2
    assert resposta.json()["media"] == 4.5
    assert api.get("/api/avaliacoes/produto/999").status_code == 404


def test_comentario_com_html_e_guardado_como_texto(api, db):
    headers = criar_cliente(db)
    criar_produto(db)

    resposta = api.post(
        "/api/avaliacoes",
        json={"produto_id": 101, "nota": 5, "comentario": "<script>alert(1)</script>"},
        headers=headers,
    )

    assert resposta.status_code == 201
    assert resposta.json()["avaliacao"]["comentario"] == "<script>alert(1)</script>"


# ============================================================
# RF-FINAL02 - FAVORITOS
# ============================================================

def test_favoritos_crud_completo(api, db):
    headers = criar_cliente(db)
    criar_produto(db)

    # CREATE
    criado = api.post(
        "/api/favoritos",
        json={"produto_id": 101, "observacao": "Comprar no mês que vem"},
        headers=headers,
    )
    assert criado.status_code == 201
    favorito = criado.json()["favorito"]
    assert favorito["produto_nome"] == "Produto 101"
    assert favorito["produto_preco"] == "100.00"
    favorito_id = favorito["id"]

    # READ
    lista = api.get("/api/favoritos", headers=headers)
    assert lista.status_code == 200
    assert lista.json()["total"] == 1

    detalhe = api.get(f"/api/favoritos/{favorito_id}", headers=headers)
    assert detalhe.status_code == 200
    assert detalhe.json()["observacao"] == "Comprar no mês que vem"

    # UPDATE
    editado = api.put(
        f"/api/favoritos/{favorito_id}",
        json={"observacao": "Presente de aniversário"},
        headers=headers,
    )
    assert editado.status_code == 200
    assert api.get(f"/api/favoritos/{favorito_id}", headers=headers).json()["observacao"] == "Presente de aniversário"

    # DELETE
    assert api.delete(f"/api/favoritos/{favorito_id}", headers=headers).status_code == 204
    assert api.get(f"/api/favoritos/{favorito_id}", headers=headers).status_code == 404
    assert db.query(Favorito).count() == 0


def test_favorito_sem_observacao_e_valido(api, db):
    headers = criar_cliente(db)
    criar_produto(db)

    resposta = api.post("/api/favoritos", json={"produto_id": 101}, headers=headers)

    assert resposta.status_code == 201
    assert resposta.json()["favorito"]["observacao"] is None


def test_favorito_duplicado_retorna_400(api, db):
    headers = criar_cliente(db)
    criar_produto(db)

    assert api.post("/api/favoritos", json={"produto_id": 101}, headers=headers).status_code == 201
    repetido = api.post("/api/favoritos", json={"produto_id": 101}, headers=headers)

    assert repetido.status_code == 400
    assert "já está nos seus favoritos" in repetido.json()["detail"]


def test_observacao_muito_longa_retorna_422(api, db):
    headers = criar_cliente(db)
    criar_produto(db)

    resposta = api.post(
        "/api/favoritos",
        json={"produto_id": 101, "observacao": "x" * 201},
        headers=headers,
    )

    assert resposta.status_code == 422


def test_favorito_de_produto_inexistente_retorna_404(api, db):
    headers = criar_cliente(db)

    assert api.post("/api/favoritos", json={"produto_id": 999}, headers=headers).status_code == 404


def test_favoritos_exigem_login(api, db):
    assert api.post("/api/favoritos", json={"produto_id": 1}).status_code in (401, 403)
    assert api.get("/api/favoritos").status_code in (401, 403)
    assert api.put("/api/favoritos/1", json={}).status_code in (401, 403)
    assert api.delete("/api/favoritos/1").status_code in (401, 403)


def test_favorito_de_outro_cliente_retorna_404(api, db):
    dono = criar_cliente(db, 1, "dono@weblue.com", "11111111111")
    outro = criar_cliente(db, 2, "outro@weblue.com", "22222222222")
    criar_produto(db)

    favorito_id = api.post(
        "/api/favoritos",
        json={"produto_id": 101},
        headers=dono,
    ).json()["favorito"]["id"]

    assert api.get(f"/api/favoritos/{favorito_id}", headers=outro).status_code == 404
    assert api.put(f"/api/favoritos/{favorito_id}", json={"observacao": "x"}, headers=outro).status_code == 404
    assert api.delete(f"/api/favoritos/{favorito_id}", headers=outro).status_code == 404
    assert db.query(Favorito).count() == 1
    # A lista do outro cliente não mostra o favorito do dono.
    assert api.get("/api/favoritos", headers=outro).json()["total"] == 0
