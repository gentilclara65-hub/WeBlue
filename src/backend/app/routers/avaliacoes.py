# ============================================================
# ROTAS DE AVALIAÇÕES DE PRODUTOS (RF-FINAL01)
# ============================================================

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_database
from ..models.avaliacao import Avaliacao
from ..models.cliente import Cliente
from ..models.produto import Produto
from ..schemas.avaliacao import AvaliacaoAtualizacao, AvaliacaoEntrada
from .pedidos import exigir_cliente_autenticado


router = APIRouter(tags=["Avaliações"])


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def serializar_avaliacao(
    avaliacao: Avaliacao,
    produto: Produto | None = None,
) -> dict:
    return {
        "id": avaliacao.id,
        "produto_id": avaliacao.produto_id,
        "produto_nome": produto.nome if produto is not None else None,
        "nota": avaliacao.nota,
        "comentario": avaliacao.comentario,
        "criado_em": (
            avaliacao.criado_em.isoformat() if avaliacao.criado_em else None
        ),
        "atualizado_em": (
            avaliacao.atualizado_em.isoformat()
            if avaliacao.atualizado_em
            else None
        ),
    }


def buscar_avaliacao_do_cliente(
    database: Session,
    avaliacao_id: int,
    cliente: Cliente,
) -> Avaliacao:
    """
    Retorna a avaliação somente se ela pertence ao cliente do token.
    Avaliações de outros clientes respondem 404 (proteção IDOR).
    """

    avaliacao = database.get(Avaliacao, avaliacao_id)

    if avaliacao is None or avaliacao.cliente_id != cliente.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avaliação não encontrada.",
        )

    return avaliacao


# ============================================================
# CREATE - AVALIAR PRODUTO
# ============================================================

@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Avaliar produto",
)
def criar_avaliacao(
    dados: AvaliacaoEntrada,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    produto = database.get(Produto, dados.produto_id)

    if produto is None or produto.status != "ATIVO":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado.",
        )

    ja_avaliou = database.scalar(
        select(Avaliacao.id).where(
            Avaliacao.cliente_id == cliente.id,
            Avaliacao.produto_id == produto.id,
        )
    )

    if ja_avaliou is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Você já avaliou este produto. Edite a avaliação existente.",
        )

    avaliacao = Avaliacao(
        cliente_id=cliente.id,
        produto_id=produto.id,
        nota=dados.nota,
        comentario=dados.comentario,
    )

    database.add(avaliacao)

    try:
        database.commit()
    except IntegrityError:
        database.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Você já avaliou este produto. Edite a avaliação existente.",
        )

    database.refresh(avaliacao)

    return {
        "mensagem": "Avaliação registrada com sucesso.",
        "avaliacao": serializar_avaliacao(avaliacao, produto),
    }


# ============================================================
# READ - LISTAR MINHAS AVALIAÇÕES
# ============================================================

@router.get("", summary="Listar minhas avaliações")
def listar_avaliacoes(
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    linhas = database.execute(
        select(Avaliacao, Produto)
        .join(Produto, Produto.id == Avaliacao.produto_id)
        .where(Avaliacao.cliente_id == cliente.id)
        .order_by(Avaliacao.criado_em.desc(), Avaliacao.id.desc())
    ).all()

    return {
        "total": len(linhas),
        "avaliacoes": [
            serializar_avaliacao(avaliacao, produto)
            for avaliacao, produto in linhas
        ],
    }


# ============================================================
# READ - AVALIAÇÕES PÚBLICAS DE UM PRODUTO
# ============================================================

@router.get(
    "/produto/{produto_id:int}",
    summary="Listar avaliações de um produto",
)
def listar_avaliacoes_do_produto(
    produto_id: int,
    database: Session = Depends(get_database),
):
    produto = database.get(Produto, produto_id)

    if produto is None or produto.status != "ATIVO":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado.",
        )

    avaliacoes = database.scalars(
        select(Avaliacao)
        .where(Avaliacao.produto_id == produto_id)
        .order_by(Avaliacao.criado_em.desc(), Avaliacao.id.desc())
    ).all()

    media = database.scalar(
        select(func.avg(Avaliacao.nota)).where(
            Avaliacao.produto_id == produto_id
        )
    )

    return {
        "produto_id": produto.id,
        "produto_nome": produto.nome,
        "total": len(avaliacoes),
        "media": round(float(media), 1) if media is not None else None,
        "avaliacoes": [
            serializar_avaliacao(avaliacao, produto)
            for avaliacao in avaliacoes
        ],
    }


# ============================================================
# READ - DETALHAR
# ============================================================

@router.get("/{avaliacao_id:int}", summary="Detalhar avaliação")
def detalhar_avaliacao(
    avaliacao_id: int,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    avaliacao = buscar_avaliacao_do_cliente(database, avaliacao_id, cliente)
    produto = database.get(Produto, avaliacao.produto_id)

    return serializar_avaliacao(avaliacao, produto)


# ============================================================
# UPDATE - ALTERAR NOTA E COMENTÁRIO
# ============================================================

@router.put("/{avaliacao_id:int}", summary="Alterar avaliação")
def atualizar_avaliacao(
    avaliacao_id: int,
    dados: AvaliacaoAtualizacao,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    avaliacao = buscar_avaliacao_do_cliente(database, avaliacao_id, cliente)

    avaliacao.nota = dados.nota
    avaliacao.comentario = dados.comentario

    database.commit()
    database.refresh(avaliacao)

    return {
        "mensagem": "Avaliação atualizada com sucesso.",
        "avaliacao": serializar_avaliacao(
            avaliacao,
            database.get(Produto, avaliacao.produto_id),
        ),
    }


# ============================================================
# DELETE - EXCLUIR AVALIAÇÃO
# ============================================================

@router.delete(
    "/{avaliacao_id:int}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Excluir avaliação",
)
def excluir_avaliacao(
    avaliacao_id: int,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    avaliacao = buscar_avaliacao_do_cliente(database, avaliacao_id, cliente)

    database.delete(avaliacao)
    database.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
