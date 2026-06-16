# API de Gerenciamento de Clientes

API REST completa para gerenciamento de clientes, desenvolvida com **FastAPI**, **PostgreSQL** e **Docker**, com suite de testes automatizados via **Pytest**.

---

## Descrição do Projeto

A aplicação expõe um CRUD completo para a entidade **Cliente**, com os seguintes campos:

| Campo | Tipo | Descrição |
|---|---|---|
| `id` | Integer | Chave primária, gerada automaticamente |
| `nome` | String | Nome do cliente — obrigatório |
| `email` | String | E-mail único — obrigatório |
| `telefone` | String | Telefone — opcional |
| `ativo` | Boolean | Status do cliente — padrão: `true` |

### Tecnologias utilizadas

- **FastAPI** — framework web
- **SQLAlchemy** — ORM para mapeamento do banco
- **Pydantic** — validação de entrada e saída
- **PostgreSQL** — banco de dados relacional
- **Docker + Docker Compose** — containerização
- **Pytest + TestClient** — testes automatizados

---

## Estrutura do Projeto

```
seu_repositorio/
├── main.py
├── database.py
├── models.py
├── schemas.py
├── conftest.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── README.md
└── tests/
    ├── __init__.py
    └── test_clientes.py
```

---

## Endpoints

| Método | Rota | Status | Descrição |
|---|---|---|---|
| POST | `/clientes` | 201 / 409 / 422 | Cria um novo cliente |
| GET | `/clientes` | 200 | Lista todos os clientes |
| GET | `/clientes/{id}` | 200 / 404 | Busca cliente por id |
| PUT | `/clientes/{id}` | 200 / 404 / 409 | Atualiza dados do cliente |
| DELETE | `/clientes/{id}` | 204 / 404 | Remove o cliente |

Documentação interativa: `http://localhost:8000/docs`

---

## Instruções para execução da aplicação

### Pré-requisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado e em execução

### Subir a aplicação completa

```bash
docker-compose up -d
```

Aguarde os containers ficarem `healthy` e acesse:

- **API:** http://localhost:8000
- **Docs (Swagger):** http://localhost:8000/docs

### Parar a aplicação

```bash
docker-compose down
```

---

## Instruções para execução dos testes

### Pré-requisitos adicionais

- Python 3.11+
- Ambiente virtual ativado

### 1. Instalar dependências

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Subir o banco de testes

```bash
docker-compose up -d db_test
```

Verifique que está `healthy`:

```bash
docker-compose ps
```

### 3. Executar os testes

```bash
pytest
```

Com cobertura de código:

```bash
pytest --cov=main --cov-report=term-missing -v
```

### Saída esperada

```
tests/test_clientes.py::test_criar_cliente_sucesso PASSED
tests/test_clientes.py::test_criar_cliente_sem_telefone PASSED
tests/test_clientes.py::test_criar_cliente_email_duplicado PASSED
tests/test_clientes.py::test_criar_cliente_ativo_padrao PASSED
tests/test_clientes.py::test_criar_cliente_payload_invalido[...] PASSED (x5)
tests/test_clientes.py::test_listar_clientes_banco_vazio PASSED
tests/test_clientes.py::test_listar_clientes_retorna_todos PASSED
tests/test_clientes.py::test_listar_clientes_verifica_campos PASSED
tests/test_clientes.py::test_buscar_cliente_por_id_sucesso PASSED
tests/test_clientes.py::test_buscar_cliente_id_inexistente PASSED
tests/test_clientes.py::test_buscar_cliente_dados_corretos PASSED
tests/test_clientes.py::test_atualizar_cliente_nome PASSED
tests/test_clientes.py::test_atualizar_cliente_email PASSED
tests/test_clientes.py::test_atualizar_cliente_desativar PASSED
tests/test_clientes.py::test_atualizar_cliente_email_duplicado PASSED
tests/test_clientes.py::test_atualizar_cliente_inexistente PASSED
tests/test_clientes.py::test_atualizar_cliente_persiste_no_banco PASSED
tests/test_clientes.py::test_deletar_cliente_sucesso PASSED
tests/test_clientes.py::test_deletar_cliente_confirma_remocao PASSED
tests/test_clientes.py::test_deletar_cliente_some_da_listagem PASSED
tests/test_clientes.py::test_deletar_cliente_inexistente PASSED
tests/test_clientes.py::test_banco_isolado_parte1 PASSED
tests/test_clientes.py::test_banco_isolado_parte2 PASSED

========= 27 passed in X.XXs =========
```
