# 🛒 Sistema de Integração de Pedidos

Sistema automatizado para integração de pedidos entre dois sistemas: leitura de CSV (Sistema A), transformação de dados, envio para API REST (Sistema B), persistência em banco de dados PostgreSQL e geração de relatórios.

## 📋 Índice

- [Sobre o Projeto](#sobre-o-projeto)
- [Funcionalidades](#funcionalidades)
- [Tecnologias Utilizadas](#tecnologias-utilizadas)
- [Pré-requisitos](#pré-requisitos)
- [Instalação](#instalação)
- [Como Usar](#como-usar)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Configuração](#configuração)
- [Migrações de Banco de Dados](#migrações-de-banco-de-dados)
- [Exemplos](#exemplos)

---

## 🎯 Sobre o Projeto

Este sistema foi desenvolvido para automatizar a integração de pedidos entre dois sistemas:

- **Sistema A**: Exporta pedidos em formato CSV
- **Sistema B**: Recebe pedidos via API REST

### Fluxo de Processamento

```
CSV → Leitura → Transformação → Validação → Banco de Dados → API → Relatórios
```

1. **Leitura**: Processa arquivo CSV com dados de pedidos
2. **Transformação**: Padroniza status e formata dados
3. **Validação**: Verifica integridade dos dados
4. **Persistência**: Salva no PostgreSQL
5. **Integração**: Envia para API externa
6. **Relatório**: Gera CSV com resumo por status

---

## ✨ Funcionalidades

- ✅ Leitura e validação de arquivo CSV
- ✅ Transformação e padronização de dados
- ✅ Normalização de status para português (PENDENTE, APROVADO, CANCELADO)
- ✅ Persistência em banco de dados PostgreSQL
- ✅ Integração com API REST externa
- ✅ Geração de relatórios em CSV
- ✅ Logs estruturados com `structlog`
- ✅ Tratamento de erros robusto
- ✅ Suporte a Docker para fácil deploy
- ✅ Migrações de banco com Alembic

---

## 🚀 Tecnologias Utilizadas

### Core
- **Python 3.11**
- **Pandas** - Manipulação de dados CSV
- **SQLAlchemy** - ORM para banco de dados
- **PostgreSQL** - Banco de dados relacional
- **Requests** - Cliente HTTP
- **Pydantic** - Validação de configuração

### DevOps
- **Docker** & **Docker Compose** - Containerização
- **Alembic** - Migrações de banco de dados

### Qualidade de Código
- **Structlog** - Logs estruturados
- **Black** - Formatação de código
- **Flake8** - Linter
- **MyPy** - Type checking

---

## 📦 Pré-requisitos

- Docker & Docker Compose
- Git

**OU** (para execução local sem Docker):
- Python 3.11+
- PostgreSQL 15+

---

## 🔧 Instalação

### Opção 1: Docker (Recomendado)

1. **Clone o repositório**
```bash
git clone <repository-url>
cd order-integration
```

2. **Construa e inicie os containers**
```bash
docker-compose build
docker-compose up -d
```

3. **Execute as migrações do banco**
```bash
docker exec -it order_integration_app alembic upgrade head
```

4. **Verifique os logs**
```bash
docker-compose logs -f app
```

### Opção 2: Instalação Local

1. **Clone o repositório**
```bash
git clone <repository-url>
cd order-integration
```

2. **Crie um ambiente virtual**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

3. **Instale as dependências**
```bash
pip install -r requirements.txt
```

4. **Configure as variáveis de ambiente**
```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

5. **Execute as migrações**
```bash
alembic upgrade head
```

6. **Execute a aplicação**
```bash
python -m src.main
```

---

## 💻 Como Usar

### 1. Prepare o arquivo CSV

Coloque seu arquivo CSV na pasta `data/` com o nome `pedidos.csv`:

```csv
id_pedido;cliente;valor;status;contagemCliente
101;João Silva;150.50;handling;1
102;Maria Santos;3,250.00;payment-approved;1
103;Pedro Costa;99.99;canceled;1
```

**Formato esperado:**
- Separador: `;` (ponto e vírgula)
- Colunas obrigatórias: `id_pedido`, `cliente`, `valor`, `status`
- Valores monetários: aceita vírgula como separador de milhar (ex: `3,250.00`)

### 2. Execute o processamento

**Com Docker:**
```bash
docker exec -it order_integration_app python -m src.main
```

**Sem Docker:**
```bash
python -m src.main
```

### 3. Verifique os resultados

- **Relatórios**: Gerados na pasta `reports/`
- **Logs**: Pasta `logs/` ou `docker-compose logs app`
- **Banco de dados**: Conecte-se ao PostgreSQL para consultar

---

## 📁 Estrutura do Projeto

```
order-integration/
├── src/                          # Código fonte
│   ├── __init__.py
│   ├── main.py                   # Ponto de entrada da aplicação
│   ├── config.py                 # Configurações (Pydantic Settings)
│   │
│   ├── models/                   # Modelos de dados (ORM)
│   │   ├── __init__.py
│   │   ├── base.py               # SQLAlchemy Base
│   │   └── order.py              # Modelo Order
│   │
│   ├── database/                 # Camada de acesso a dados
│   │   ├── __init__.py
│   │   ├── connection.py         # Gerenciamento de conexões
│   │   └── repository.py         # Repository pattern
│   │
│   ├── services/                 # Lógica de negócio
│   │   ├── __init__.py
│   │   ├── csv_reader.py         # Leitura de CSV
│   │   ├── transformer.py        # Transformação de dados
│   │   ├── api_client.py         # Cliente HTTP
│   │   └── report_generator.py   # Geração de relatórios
│   │
│   └── utils/                    # Utilitários
│       ├── __init__.py
│       └── logger.py             # Configuração de logs
│
├── alembic/                      # Migrações de banco
│   ├── versions/
│   │   └── 001_create_orders_table.py
│   ├── env.py
│   └── script.py.mako
│
├── data/                         # Arquivos CSV de entrada
│   └── pedidos.csv
│
├── reports/                      # Relatórios gerados
│
├── logs/                         # Arquivos de log
│
├── docker-compose.yml            # Orquestração Docker
├── Dockerfile                    # Imagem Python
├── requirements.txt              # Dependências Python
├── alembic.ini                   # Configuração Alembic
├── ALEMBIC_GUIDE.md             # Guia de migrações
└── README.md                     # Este arquivo
```

---

## ⚙️ Configuração

### Variáveis de Ambiente

Configure no arquivo `.env` ou via variáveis de ambiente:

```bash
# Banco de Dados
DATABASE_URL=postgresql://orders_user:orders_pass@db:5432/orders_db

# API Externa
API_BASE_URL=https://jsonplaceholder.typicode.com
API_TIMEOUT=30

# Logging
LOG_LEVEL=INFO

# Arquivos
CSV_FILENAME=pedidos.csv
```

### Configuração via docker-compose.yml

```yaml
environment:
  - DATABASE_URL=postgresql://orders_user:orders_pass@db:5432/orders_db
  - API_BASE_URL=https://jsonplaceholder.typicode.com
  - LOG_LEVEL=INFO
```

---

## 🗄️ Migrações de Banco de Dados

O projeto usa **Alembic** para gerenciar o schema do banco de dados.

### Estrutura da Tabela `orders`

| Coluna         | Tipo          | Descrição                        |
|----------------|---------------|----------------------------------|
| id             | INTEGER (PK)  | ID interno auto-incremento       |
| order_id       | INTEGER       | ID do pedido (único)             |
| customer       | VARCHAR(255)  | Nome do cliente                  |
| amount         | NUMERIC(10,2) | Valor do pedido                  |
| status         | VARCHAR(50)   | Status (PENDENTE/APROVADO/CANCELADO) |
| created_at     | TIMESTAMP     | Data de criação                  |
| updated_at     | TIMESTAMP     | Data de atualização              |
| sent_to_api_at | TIMESTAMP     | Data de envio para API           |

**Índices:**
- `ix_orders_order_id` (unique)
- `ix_orders_status`
- `ix_orders_status_amount` (composto para relatórios)

---

## 📊 Exemplos

### Exemplo de Execução

```bash
$ docker exec -it order_integration_app python -m src.main

2025-12-23T10:30:00.123456Z [info     ] ORDER INTEGRATION SYSTEM STARTED
2025-12-23T10:30:00.234567Z [info     ] database_connection_successful
2025-12-23T10:30:00.345678Z [info     ] reading_csv_file               file_path=/app/data/pedidos.csv
2025-12-23T10:30:00.456789Z [info     ] csv_file_read_successfully     rows=10
2025-12-23T10:30:00.567890Z [info     ] orders_transformed             count=10
2025-12-23T10:30:01.123456Z [info     ] order_created_in_database      order_id=101
2025-12-23T10:30:01.234567Z [info     ] order_sent_successfully        order_id=101
...
2025-12-23T10:30:05.123456Z [info     ] report_generated_successfully  path=/app/reports/order_summary_20251223_103005.csv
2025-12-23T10:30:05.234567Z [info     ] ORDER INTEGRATION COMPLETED SUCCESSFULLY
```

### Exemplo de Relatório Gerado

**Arquivo:** `reports/order_summary_20251223_103005.csv`

```csv
status,total_orders,total_amount
APROVADO,5,12500.00
CANCELADO,2,450.00
PENDENTE,3,3250.50
TOTAL,10,16200.50
```
---

## 📝 Logs

Os logs são estruturados usando `structlog` e incluem:

- **Timestamp** ISO 8601
- **Nível** (info, warning, error)
- **Evento** (nome da operação)
- **Contexto** (dados relevantes)

### Visualizar logs em tempo real

```bash
docker-compose logs -f app
```
---