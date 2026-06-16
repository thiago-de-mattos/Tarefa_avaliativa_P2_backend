from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import Base, engine, get_db
from models import Cliente
from schemas import ClienteCreate, ClienteUpdate, ClienteResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API de Gerenciamento de Clientes",
    description="CRUD completo de clientes com FastAPI e PostgreSQL",
    version="1.0.0",
)


# ── CREATE ────────────────────────────────────────────────────────────────────
@app.post("/clientes", response_model=ClienteResponse, status_code=201)
def criar_cliente(cliente: ClienteCreate, db: Session = Depends(get_db)):
    """Cria um novo cliente."""
    existente = db.query(Cliente).filter(Cliente.email == cliente.email).first()
    if existente:
        raise HTTPException(status_code=409, detail="E-mail já cadastrado")

    db_cliente = Cliente(
        nome=cliente.nome,
        email=cliente.email,
        telefone=cliente.telefone,
        ativo=cliente.ativo,
    )
    db.add(db_cliente)
    db.commit()
    db.refresh(db_cliente)
    return db_cliente


# ── READ ALL ──────────────────────────────────────────────────────────────────
@app.get("/clientes", response_model=List[ClienteResponse], status_code=200)
def listar_clientes(db: Session = Depends(get_db)):
    """Retorna todos os clientes cadastrados."""
    return db.query(Cliente).all()


# ── READ ONE ──────────────────────────────────────────────────────────────────
@app.get("/clientes/{id}", response_model=ClienteResponse, status_code=200)
def buscar_cliente(id: int, db: Session = Depends(get_db)):
    """Retorna um cliente pelo id ou 404 se não existir."""
    cliente = db.query(Cliente).filter(Cliente.id == id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return cliente


# ── UPDATE ────────────────────────────────────────────────────────────────────
@app.put("/clientes/{id}", response_model=ClienteResponse, status_code=200)
def atualizar_cliente(id: int, dados: ClienteUpdate, db: Session = Depends(get_db)):
    """Atualiza parcialmente os dados de um cliente."""
    cliente = db.query(Cliente).filter(Cliente.id == id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    # Verifica duplicidade de e-mail se estiver sendo alterado
    if dados.email and dados.email != cliente.email:
        email_em_uso = db.query(Cliente).filter(Cliente.email == dados.email).first()
        if email_em_uso:
            raise HTTPException(status_code=409, detail="E-mail já cadastrado")

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(cliente, campo, valor)

    db.commit()
    db.refresh(cliente)
    return cliente


# ── DELETE ────────────────────────────────────────────────────────────────────
@app.delete("/clientes/{id}", status_code=204)
def deletar_cliente(id: int, db: Session = Depends(get_db)):
    """Remove um cliente pelo id ou 404 se não existir."""
    cliente = db.query(Cliente).filter(Cliente.id == id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    db.delete(cliente)
    db.commit()
    return None
