# ============================================================
# ROTAS DE CUPONS DE DESCONTO (RF-007)
# ============================================================

from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_database
from ..models.cupom import Cupom
from ..models.produto import Produto
from ..schemas.cupom import CupomEntrada, ValidarCupomRequest
from ..services.admin_security import verificar_token_admin
from ..services.cupons import calcular_desconto


router = APIRouter(tags=["Cupons de Desconto"])

seguranca_admin = HTTPBearer(auto_error=False)


# ============================================================
# AUTENTICAÇÃO DO ADMINISTRADOR
# ============================================================

def obter_admin_opcional(
    credenciais: HTTPAuthorizationCredentials | None = Depends(seguranca_admin),
    database: Session = Depends(get_database),
) -> int | None:
    """Retorna o id do administrador ou None quando não há token."""

    if credenciais is None:
        return None

    admin_id = verificar_token_admin(credenciais.credentials, database)

    if admin_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token administrativo inválido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return admin_id


def exigir_admin(admin_id: int | None = Depends(obter_admin_opcional)) -> int:
    if admin_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticação de administrador necessária.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return admin_id


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================

def descrever_cupom(cupom: Cupom) -> str:
    valor = Decimal(str(cupom.valor))

    if cupom.tipo == "percentual":
        return f"{valor.normalize():f}% de desconto"

    return f"R$ {valor:.2f} de desconto"


def serializar_cupom(cupom: Cupom) -> dict:
    return {
        "id": cupom.id,
        "codigo": cupom.codigo,
        "tipo": cupom.tipo,
        "valor": float(cupom.valor),
        "descricao": descrever_cupom(cupom),
        "minimo": float(cupom.minimo),
        "limite": (
            float(cupom.limite)
            if cupom.limite is not None
            else None
        ),
        "ativo": cupom.ativo,
        "criado_em": (
            cupom.criado_em.isoformat()
            if cupom.criado_em
            else None
        ),
    }


def buscar_cupom(database: Session, cupom_id: int) -> Cupom:
    cupom = database.get(Cupom, cupom_id)

    if cupom is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cupom não encontrado.",
        )

    return cupom


def garantir_codigo_unico(
    database: Session,
    codigo: str,
    ignorar_id: int | None = None,
) -> None:
    consulta = select(Cupom.id).where(Cupom.codigo == codigo)

    if ignorar_id is not None:
        consulta = consulta.where(Cupom.id != ignorar_id)

    if database.scalar(consulta) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe um cupom com este código.",
        )


# ============================================================
# READ - LISTAR
# ============================================================

@router.get("", summary="Listar cupons")
def listar_cupons(
    incluir_inativos: bool = False,
    database: Session = Depends(get_database),
    admin_id: int | None = Depends(obter_admin_opcional),
):
    """
    Lista os cupons ativos (rota pública, usada na página de cupons).

    Com `incluir_inativos=true` e token de administrador, lista
    também os cupons desativados (painel administrativo).
    """

    if incluir_inativos and admin_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticação de administrador necessária.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    consulta = select(Cupom).order_by(Cupom.codigo)

    if not incluir_inativos:
        consulta = consulta.where(Cupom.ativo.is_(True))

    cupons = database.scalars(consulta).all()

    return {
        "total": len(cupons),
        "cupons": [serializar_cupom(cupom) for cupom in cupons],
    }


# ============================================================
# READ - DETALHAR
# ============================================================

@router.get("/{cupom_id:int}", summary="Detalhar cupom")
def detalhar_cupom(
    cupom_id: int,
    database: Session = Depends(get_database),
    admin_id: int = Depends(exigir_admin),
):
    return serializar_cupom(buscar_cupom(database, cupom_id))


# ============================================================
# CREATE
# ============================================================

@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar cupom",
)
def criar_cupom(
    dados: CupomEntrada,
    database: Session = Depends(get_database),
    admin_id: int = Depends(exigir_admin),
):
    garantir_codigo_unico(database, dados.codigo)

    cupom = Cupom(**dados.model_dump())
    database.add(cupom)

    try:
        database.commit()
    except IntegrityError:
        database.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe um cupom com este código.",
        )

    database.refresh(cupom)

    return {
        "mensagem": "Cupom cadastrado com sucesso.",
        "cupom": serializar_cupom(cupom),
    }


# ============================================================
# UPDATE
# ============================================================

@router.put("/{cupom_id:int}", summary="Alterar cupom")
def atualizar_cupom(
    cupom_id: int,
    dados: CupomEntrada,
    database: Session = Depends(get_database),
    admin_id: int = Depends(exigir_admin),
):
    cupom = buscar_cupom(database, cupom_id)
    garantir_codigo_unico(database, dados.codigo, ignorar_id=cupom.id)

    for campo, valor in dados.model_dump().items():
        setattr(cupom, campo, valor)

    try:
        database.commit()
    except IntegrityError:
        database.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Já existe um cupom com este código.",
        )

    database.refresh(cupom)

    return {
        "mensagem": "Cupom atualizado com sucesso.",
        "cupom": serializar_cupom(cupom),
    }


# ============================================================
# DELETE
# ============================================================

@router.delete(
    "/{cupom_id:int}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Excluir cupom",
)
def excluir_cupom(
    cupom_id: int,
    database: Session = Depends(get_database),
    admin_id: int = Depends(exigir_admin),
):
    cupom = buscar_cupom(database, cupom_id)

    # Os pedidos guardam o código do cupom como texto, então
    # o histórico de vendas continua íntegro após a exclusão.
    database.delete(cupom)
    database.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ============================================================
# VALIDAR CUPOM NO CARRINHO
# ============================================================

@router.post("/validar", summary="Validar cupom para o carrinho")
def validar_cupom(
    dados: ValidarCupomRequest,
    db: Session = Depends(get_database),
):
    quantidades = {}

    for item in dados.itens:
        quantidades[item.produto_id] = (
            quantidades.get(item.produto_id, 0)
            + item.quantidade
        )

    produto_ids = list(quantidades.keys())

    produtos = db.scalars(
        select(Produto).where(Produto.id.in_(produto_ids))
    ).all()

    produtos_por_id = {
        produto.id: produto
        for produto in produtos
    }

    if len(produtos_por_id) != len(produto_ids):
        raise HTTPException(
            status_code=404,
            detail="Um ou mais produtos do carrinho não foram encontrados.",
        )

    subtotal = Decimal("0.00")

    for produto_id, quantidade in quantidades.items():
        produto = produtos_por_id[produto_id]

        if produto.status != "ATIVO":
            raise HTTPException(
                status_code=400,
                detail=f'O produto "{produto.nome}" não está disponível.',
            )

        preco = Decimal(str(produto.preco))
        subtotal += preco * quantidade

    try:
        resultado = calcular_desconto(
            dados.codigo,
            subtotal,
            db,
        )

    except ValueError as erro:
        raise HTTPException(
            status_code=400,
            detail=str(erro),
        )

    return {
        "valido": True,
        "codigo": resultado["codigo"],
        "subtotal": float(resultado["subtotal"]),
        "desconto": float(resultado["desconto"]),
        "total": float(resultado["total"]),
        "mensagem": "Cupom aplicado com sucesso!",
    }
