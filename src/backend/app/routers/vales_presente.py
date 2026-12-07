# ============================================================
# ROTAS DE VALE-PRESENTE (RF-008)
# ============================================================

from datetime import date, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_database
from ..models.cliente import Cliente
from ..models.vale_presente import ValePresente
from ..schemas.vale_presente import (
    ValePresenteAtualizacao,
    ValePresenteEntrada,
)
from ..services.vales import (
    CodigoValeIndisponivel,
    VALIDADE_DIAS,
    gerar_codigo as gerar_codigo_vale,
)
from .pedidos import exigir_cliente_autenticado, simular_pagamento


router = APIRouter(tags=["Vale-Presente"])



# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def gerar_codigo(database: Session) -> str:
    """Gera o código VALE-XXXXXXXX (regra em services/vales.py)."""

    try:
        return gerar_codigo_vale(database)
    except CodigoValeIndisponivel:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Não foi possível gerar o código do vale. Tente novamente.",
        )


def serializar_vale(vale: ValePresente) -> dict:
    return {
        "id": vale.id,
        "codigo": vale.codigo,
        "pedido_id": vale.pedido_id,
        "valor": str(vale.valor),
        "saldo": str(vale.saldo),
        "nome_destinatario": vale.nome_destinatario,
        "email_destinatario": vale.email_destinatario,
        "mensagem": vale.mensagem,
        "metodo_pagamento": vale.metodo_pagamento,
        "status": vale.status,
        "validade": vale.validade.isoformat(),
        "pode_alterar": vale_pode_ser_alterado(vale),
        "criado_em": (
            vale.criado_em.isoformat()
            if vale.criado_em
            else None
        ),
    }


def vale_pode_ser_alterado(vale: ValePresente) -> bool:
    """Só vales ativos e ainda não utilizados podem mudar."""

    return (
        vale.status == "ATIVO"
        and Decimal(str(vale.saldo)) == Decimal(str(vale.valor))
    )


def buscar_vale_do_cliente(
    database: Session,
    vale_id: int,
    cliente: Cliente,
) -> ValePresente:
    """
    Retorna o vale somente se ele foi comprado pelo cliente do
    token. Vales de outros clientes respondem 404 (proteção IDOR).
    """

    vale = database.get(ValePresente, vale_id)

    if vale is None or vale.cliente_id != cliente.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vale-presente não encontrado.",
        )

    return vale


# ============================================================
# CREATE - COMPRAR VALE-PRESENTE
# ============================================================

@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Comprar vale-presente",
)
def criar_vale(
    dados: ValePresenteEntrada,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    if not simular_pagamento(dados.metodo_pagamento):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Forma de pagamento inválida ou não aceita.",
        )

    vale = ValePresente(
        codigo=gerar_codigo(database),
        cliente_id=cliente.id,
        valor=dados.valor,
        saldo=dados.valor,
        nome_destinatario=dados.nome_destinatario,
        email_destinatario=dados.email_destinatario,
        mensagem=dados.mensagem,
        metodo_pagamento=dados.metodo_pagamento,
        status="ATIVO",
        validade=date.today() + timedelta(days=VALIDADE_DIAS),
    )

    database.add(vale)
    database.commit()
    database.refresh(vale)

    return {
        "mensagem": "Vale-presente comprado com sucesso.",
        "vale": serializar_vale(vale),
    }


# ============================================================
# READ - LISTAR
# ============================================================

@router.get("", summary="Listar meus vales-presente")
def listar_vales(
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    vales = database.scalars(
        select(ValePresente)
        .where(ValePresente.cliente_id == cliente.id)
        .order_by(ValePresente.criado_em.desc(), ValePresente.id.desc())
    ).all()

    return {
        "total": len(vales),
        "vales": [serializar_vale(vale) for vale in vales],
    }


# ============================================================
# READ - DETALHAR
# ============================================================

@router.get("/{vale_id:int}", summary="Detalhar vale-presente")
def detalhar_vale(
    vale_id: int,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    return serializar_vale(buscar_vale_do_cliente(database, vale_id, cliente))


# ============================================================
# UPDATE - ALTERAR DESTINATÁRIO E MENSAGEM
# ============================================================

@router.put("/{vale_id:int}", summary="Alterar destinatário do vale")
def atualizar_vale(
    vale_id: int,
    dados: ValePresenteAtualizacao,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    vale = buscar_vale_do_cliente(database, vale_id, cliente)

    if not vale_pode_ser_alterado(vale):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este vale já foi utilizado e não pode ser alterado.",
        )

    vale.nome_destinatario = dados.nome_destinatario
    vale.email_destinatario = dados.email_destinatario
    vale.mensagem = dados.mensagem

    database.commit()
    database.refresh(vale)

    return {
        "mensagem": "Vale-presente atualizado com sucesso.",
        "vale": serializar_vale(vale),
    }


# ============================================================
# DELETE - CANCELAR VALE
# ============================================================

@router.delete(
    "/{vale_id:int}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancelar vale-presente",
)
def excluir_vale(
    vale_id: int,
    database: Session = Depends(get_database),
    cliente: Cliente = Depends(exigir_cliente_autenticado),
):
    vale = buscar_vale_do_cliente(database, vale_id, cliente)

    if not vale_pode_ser_alterado(vale):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este vale já foi utilizado e não pode ser cancelado.",
        )

    # Pagamento simulado: o cancelamento equivale ao estorno.
    database.delete(vale)
    database.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
