import pytest

# ══════════════════════════════════════════════════════════════════════════════
# CREATE — POST /clientes
# ══════════════════════════════════════════════════════════════════════════════

def test_criar_cliente_sucesso(client):
    payload = {"nome": "João Costa", "email": "joao@email.com", "telefone": "11988880000"}
    response = client.post("/clientes", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["nome"] == "João Costa"
    assert data["email"] == "joao@email.com"
    assert data["telefone"] == "11988880000"
    assert data["ativo"] is True
    assert "id" in data


def test_criar_cliente_sem_telefone(client):
    """Telefone é opcional — deve criar com sucesso."""
    payload = {"nome": "Ana Lima", "email": "ana@email.com"}
    response = client.post("/clientes", json=payload)

    assert response.status_code == 201
    assert response.json()["telefone"] is None


def test_criar_cliente_email_duplicado(client, cliente_existente):
    """Mesmo e-mail não pode ser cadastrado duas vezes."""
    payload = {"nome": "Outro Nome", "email": cliente_existente["email"]}
    response = client.post("/clientes", json=payload)

    assert response.status_code == 409


def test_criar_cliente_ativo_padrao(client):
    """Ativo deve ser True por padrão."""
    payload = {"nome": "Carlos Souza", "email": "carlos@email.com"}
    response = client.post("/clientes", json=payload)

    assert response.status_code == 201
    assert response.json()["ativo"] is True


@pytest.mark.parametrize("payload", [
    {"nome": "",          "email": "a@b.com"},   # nome vazio
    {"nome": "   ",       "email": "a@b.com"},   # nome só espaços
    {"nome": "Válido",    "email": "nao-email"},  # e-mail inválido
    {"email": "a@b.com"},                         # nome ausente
    {"nome": "Válido"},                           # e-mail ausente
])
def test_criar_cliente_payload_invalido(client, payload):
    response = client.post("/clientes", json=payload)
    assert response.status_code == 422


# ══════════════════════════════════════════════════════════════════════════════
# READ ALL — GET /clientes
# ══════════════════════════════════════════════════════════════════════════════

def test_listar_clientes_banco_vazio(client):
    response = client.get("/clientes")

    assert response.status_code == 200
    assert response.json() == []


def test_listar_clientes_retorna_todos(client):
    client.post("/clientes", json={"nome": "A", "email": "a@a.com"})
    client.post("/clientes", json={"nome": "B", "email": "b@b.com"})
    client.post("/clientes", json={"nome": "C", "email": "c@c.com"})

    response = client.get("/clientes")

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_listar_clientes_verifica_campos(client, cliente_existente):
    response = client.get("/clientes")

    assert response.status_code == 200
    cliente = response.json()[0]
    assert "id" in cliente
    assert "nome" in cliente
    assert "email" in cliente
    assert "ativo" in cliente


# ══════════════════════════════════════════════════════════════════════════════
# READ ONE — GET /clientes/{id}
# ══════════════════════════════════════════════════════════════════════════════

def test_buscar_cliente_por_id_sucesso(client, cliente_existente):
    cliente_id = cliente_existente["id"]
    response = client.get(f"/clientes/{cliente_id}")

    assert response.status_code == 200
    assert response.json()["id"] == cliente_id
    assert response.json()["email"] == cliente_existente["email"]


def test_buscar_cliente_id_inexistente(client):
    response = client.get("/clientes/99999")

    assert response.status_code == 404


def test_buscar_cliente_dados_corretos(client, cliente_existente):
    """Verifica que os dados retornados batem exatamente com o que foi criado."""
    cliente_id = cliente_existente["id"]
    response = client.get(f"/clientes/{cliente_id}")

    data = response.json()
    assert data["nome"] == cliente_existente["nome"]
    assert data["email"] == cliente_existente["email"]
    assert data["telefone"] == cliente_existente["telefone"]
    assert data["ativo"] == cliente_existente["ativo"]


# ══════════════════════════════════════════════════════════════════════════════
# UPDATE — PUT /clientes/{id}
# ══════════════════════════════════════════════════════════════════════════════

def test_atualizar_cliente_nome(client, cliente_existente):
    cliente_id = cliente_existente["id"]
    response = client.put(f"/clientes/{cliente_id}", json={"nome": "Maria Souza"})

    assert response.status_code == 200
    assert response.json()["nome"] == "Maria Souza"
    assert response.json()["email"] == cliente_existente["email"]  # não alterado


def test_atualizar_cliente_email(client, cliente_existente):
    cliente_id = cliente_existente["id"]
    response = client.put(f"/clientes/{cliente_id}", json={"email": "novo@email.com"})

    assert response.status_code == 200
    assert response.json()["email"] == "novo@email.com"


def test_atualizar_cliente_desativar(client, cliente_existente):
    cliente_id = cliente_existente["id"]
    response = client.put(f"/clientes/{cliente_id}", json={"ativo": False})

    assert response.status_code == 200
    assert response.json()["ativo"] is False


def test_atualizar_cliente_email_duplicado(client, cliente_existente):
    """Não deve permitir atualizar para um e-mail já em uso por outro cliente."""
    outro = client.post("/clientes", json={"nome": "Outro", "email": "outro@email.com"})
    outro_id = outro.json()["id"]

    response = client.put(
        f"/clientes/{outro_id}",
        json={"email": cliente_existente["email"]}
    )
    assert response.status_code == 409


def test_atualizar_cliente_inexistente(client):
    response = client.put("/clientes/99999", json={"nome": "Fantasma"})

    assert response.status_code == 404


def test_atualizar_cliente_persiste_no_banco(client, cliente_existente):
    """Confirma persistência buscando o cliente após atualizar."""
    cliente_id = cliente_existente["id"]
    client.put(f"/clientes/{cliente_id}", json={"nome": "Nome Atualizado"})

    response = client.get(f"/clientes/{cliente_id}")
    assert response.json()["nome"] == "Nome Atualizado"


# ══════════════════════════════════════════════════════════════════════════════
# DELETE — DELETE /clientes/{id}
# ══════════════════════════════════════════════════════════════════════════════

def test_deletar_cliente_sucesso(client, cliente_existente):
    cliente_id = cliente_existente["id"]
    response = client.delete(f"/clientes/{cliente_id}")

    assert response.status_code == 204


def test_deletar_cliente_confirma_remocao(client, cliente_existente):
    """Após deletar, GET deve retornar 404."""
    cliente_id = cliente_existente["id"]
    client.delete(f"/clientes/{cliente_id}")

    response = client.get(f"/clientes/{cliente_id}")
    assert response.status_code == 404


def test_deletar_cliente_some_da_listagem(client, cliente_existente):
    """Após deletar, cliente não deve aparecer na listagem."""
    cliente_id = cliente_existente["id"]
    client.delete(f"/clientes/{cliente_id}")

    lista = client.get("/clientes").json()
    ids = [c["id"] for c in lista]
    assert cliente_id not in ids


def test_deletar_cliente_inexistente(client):
    response = client.delete("/clientes/99999")

    assert response.status_code == 404


# ══════════════════════════════════════════════════════════════════════════════
# ISOLAMENTO
# ══════════════════════════════════════════════════════════════════════════════

def test_banco_isolado_parte1(client):
    """Cria um cliente — o próximo teste não deve vê-lo."""
    client.post("/clientes", json={"nome": "Temporário", "email": "temp@email.com"})
    assert len(client.get("/clientes").json()) == 1


def test_banco_isolado_parte2(client):
    """Banco deve estar vazio — cliente do teste anterior não persiste."""
    response = client.get("/clientes")
    assert response.json() == []
