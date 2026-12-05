# Sistema de Gestão de Galões

Aplicação web desenvolvida como projeto de banco de dados para controle de clientes, lotes de estoque, rastreio individual de galões e registro de transações (vendas, trocas e empréstimos).

## Tecnologias

- Python 3.11 (Streamlit, Pandas, mysql-connector-python)
- MySQL 8.0
- phpMyAdmin
- Docker e Docker Compose

## Estrutura do Projeto

- `app.py`: interface web, autenticação, controle de acesso por perfil e telas de CRUD.
- `db.py`: camada de conexão e execução de consultas/comandos no MySQL.
- `script.sql`: criação do banco, tabelas, chaves, restrições e dados iniciais.
- `docker-compose.yml`: orquestração dos containers do MySQL, aplicação e phpMyAdmin.
- `Dockerfile` e `requirements.txt`: imagem e dependências da aplicação Python.

## Banco de Dados

O esquema `gestao_galoes` é composto por 6 tabelas:

- `USUARIO`: controle de acesso com perfis `ADMIN` e `COMUM`.
- `CLIENTE`: cadastro básico de clientes.
- `ESTOQUE`: controle de lotes (20L e 10L) com validações `CHECK` para quantidade não negativa e data de validade maior ou igual à fabricação.
- `GALAO`: rastreio individual vinculado ao lote e ao cliente atual (`NULL` quando está na empresa).
- `TRANSACAO`: registro financeiro de vendas, trocas e empréstimos.
- `ITEM_TRANSACAO`: tabela associativa (N:N) entre transações e galões movimentados (entrega ou devolução).

## Como Executar

Com o Docker instalado, execute na pasta do projeto:

```bash
docker-compose up -d --build
```

Para parar os containers:

```bash
docker-compose down
```

Para zerar o banco de dados e rodar o `script.sql` novamente do início:

```bash
docker-compose down -v
docker-compose up -d --build
```

## Acessos

- **Aplicação:** `http://localhost:8501`
- **phpMyAdmin:** `http://localhost:8080` (usuário `root`, senha `root`)

## Usuários Padrão (Aplicação)

| Perfil | Login | Senha |
| :--- | :--- | :--- |
| ADMIN | `admin` | `admin` |
| COMUM | `operador` | `operador` |

O perfil `ADMIN` tem acesso adicional ao Painel Administrativo (indicadores financeiros, galões com clientes e cadastro de novos usuários).