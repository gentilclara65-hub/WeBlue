# ============================================================
# ROTAS DE FAVORITOS (RF-FINAL02)
# ============================================================

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_database
from ..models.cliente import Cliente
from ..models.favorito import Favorito
from ..models.produto import Produto
from ..schemas.favorito import FavoritoAtualizacao, FavoritoEntrada
from .pedidos import exigir_cliente_autenticado


router = APIRouter(tags=["Favoritos"])


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def serializar_favorito(favorito: Favorito, produto: Produto | None) -> dict:
    return {
        "id": favorito.id,
        "produto_id": favorito.produto_id,
        "produto_nome": produto.nome if produto is not None else None,
        "produto_preco": (
            str(produto.preco) if produto is not None else None
        ),
        "produto_imagem_url": (
            produto.imagem_url if produto is not None else None
        ),
        "observacao": favorito.observacao,
        "criado_em": (
            favorito.criado_em.isoformat() if favorito.criado_em else None
        ),
        "atualizado_em": (
            favorito.atualizado_em.isoformat()
            if favorito.atualizado_em
            else None
        ),
    }


def buscar_favorito_do_cliente(
    database: Session,
    favorito_id: int,
    cliente: Cliente,
) -> Favorito:
    """
    Retorna o favorito somente se ele pertence ao cliente do token.
    Favoritos de outros clientes respondem 404 (proteção IDOR).
    """

    favorito = database.get(Favorito, favorito_id)

    if favorito is None or favorito.cliente_id != cliente.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Favorito não encontrado.",
        )

    return favorito


# ============================================================
# CREATE - FAVORITAR PRODUTO
# ============================================================

@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Favoritar produto",
)
def criar_favorito(
    dados: FavoritoEntrada,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    produto = database.get(Produto, dados.produto_id)

    if produto is None or produto.status != "ATIVO":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado.",
        )

    ja_favoritou = database.scalar(
        select(Favorito.id).where(
            Favorito.cliente_id == cliente.id,
            Favorito.produto_id == produto.id,
        )
    )

    if ja_favoritou is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este produto já está nos seus favoritos.",
        )

    favorito = Favorito(
        cliente_id=cliente.id,
        produto_id=produto.id,
        observacao=dados.observacao,
    )

    database.add(favorito)

    try:
        database.commit()
    except IntegrityError:
        database.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este produto já está nos seus favoritos.",
        )

    database.refresh(favorito)

    return {
        "mensagem": "Produto adicionado aos favoritos.",
        "favorito": serializar_favorito(favorito, produto),
    }


# ============================================================
# READ - LISTAR MEUS FAVORITOS
# ============================================================

@router.get("", summary="Listar meus favoritos")
def listar_favoritos(
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    linhas = database.execute(
        select(Favorito, Produto)
        .join(Produto, Produto.id == Favorito.produto_id)
        .where(Favorito.cliente_id == cliente.id)
        .order_by(Favorito.criado_em.desc(), Favorito.id.desc())
    ).all()

    return {
        "total": len(linhas),
        "favoritos": [
            serializar_favorito(favorito, produto)
            for favorito, produto in linhas
        ],
    }


# ============================================================
# READ - DETALHAR
# ============================================================

@router.get("/{favorito_id:int}", summary="Detalhar favorito")
def detalhar_favorito(
    favorito_id: int,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    favorito = buscar_favorito_do_cliente(database, favorito_id, cliente)

    return serializar_favorito(
        favorito,
        database.get(Produto, favorito.produto_id),
    )


# ============================================================
# UPDATE - ALTERAR OBSERVAÇÃO
# ============================================================

@router.put("/{favorito_id:int}", summary="Alterar observação do favorito")
def atualizar_favorito(
    favorito_id: int,
    dados: FavoritoAtualizacao,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    favorito = buscar_favorito_do_cliente(database, favorito_id, cliente)

    favorito.observacao = dados.observacao

    database.commit()
    database.refresh(favorito)

    return {
        "mensagem": "Favorito atualizado com sucesso.",
        "favorito": serializar_favorito(
            favorito,
            database.get(Produto, favorito.produto_id),
        ),
    }


# ============================================================
# DELETE - REMOVER DOS FAVORITOS
# ============================================================

@router.delete(
    "/{favorito_id:int}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remover dos favoritos",
)
def excluir_favorito(
    favorito_id: int,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    favorito = buscar_favorito_do_cliente(database, favorito_id, cliente)

    database.delete(favorito)
    database.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
