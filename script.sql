-- Criação e seleção do banco de dados do projeto
CREATE DATABASE IF NOT EXISTS gestao_galoes;
USE gestao_galoes;

-- ==========================================
-- 1. USUÁRIOS DO SISTEMA (CONTROLE DE ACESSO)
-- ==========================================
CREATE TABLE USUARIO (
    Id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    Nome VARCHAR(100) NOT NULL,
    Login VARCHAR(50) NOT NULL UNIQUE, -- Impede dois usuários com o mesmo login
    Senha VARCHAR(100) NOT NULL,
    Perfil ENUM('ADMIN', 'COMUM') NOT NULL DEFAULT 'COMUM'
);

-- ==========================================
-- 2. CLIENTES
-- ==========================================
CREATE TABLE CLIENTE (
    Id_cliente INT AUTO_INCREMENT PRIMARY KEY,
    Nome VARCHAR(100) NOT NULL,
    Endereco VARCHAR(200) NOT NULL,
    Telefone VARCHAR(20) NOT NULL
);

-- ==========================================
-- 3. ESTOQUE (CONTROLE POR LOTES)
-- ==========================================
CREATE TABLE ESTOQUE (
    Id_estoque INT AUTO_INCREMENT PRIMARY KEY,
    Litragem ENUM('20L', '10L') NOT NULL,
    Data_fabricacao DATE NOT NULL,
    Data_validade DATE NOT NULL,
    Quantidade INT NOT NULL DEFAULT 0,
    Ativo BOOLEAN NOT NULL DEFAULT TRUE,
    -- Regras de integridade aplicadas direto no banco
    CONSTRAINT chk_datas_estoque CHECK (Data_validade >= Data_fabricacao),
    CONSTRAINT chk_qtd_estoque CHECK (Quantidade >= 0)
);

-- ==========================================
-- 4. GALÕES (RASTREIO INDIVIDUAL)
-- ==========================================
CREATE TABLE GALAO (
    Id_galao INT AUTO_INCREMENT PRIMARY KEY,
    Ativo BOOLEAN NOT NULL DEFAULT TRUE,
    -- Id_cliente pode ser NULL: quando está NULL, significa que o galão está na empresa
    Id_cliente INT NULL,
    Id_estoque INT NOT NULL,
    -- Se o cliente for excluído, o galão volta a ficar sem detentor (SET NULL)
    CONSTRAINT fk_galao_cliente FOREIGN KEY (Id_cliente)
        REFERENCES CLIENTE(Id_cliente) ON DELETE SET NULL,
    -- Não permite excluir um lote que ainda possui galões vinculados
    CONSTRAINT fk_galao_estoque FOREIGN KEY (Id_estoque)
        REFERENCES ESTOQUE(Id_estoque) ON DELETE RESTRICT
);

-- ==========================================
-- 5. TRANSAÇÕES (VENDAS, TROCAS E EMPRÉSTIMOS)
-- ==========================================
CREATE TABLE TRANSACAO (
    Id_transacao INT AUTO_INCREMENT PRIMARY KEY,
    Data_transacao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Tipo ENUM('venda_completa', 'troca', 'emprestimo') NOT NULL,
    Valor DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    Forma_pagamento ENUM('pix', 'dinheiro', 'cartao', 'fiado') NOT NULL,
    Status_pagamento ENUM('pago', 'pendente') NOT NULL DEFAULT 'pendente',
    Data_pagamento DATE NULL, -- Fica NULL enquanto o status for 'pendente'
    Id_cliente INT NOT NULL,
    CONSTRAINT chk_valor_transacao CHECK (Valor >= 0),
    -- Impede excluir cliente que já tem histórico financeiro registrado
    CONSTRAINT fk_transacao_cliente FOREIGN KEY (Id_cliente)
        REFERENCES CLIENTE(Id_cliente) ON DELETE RESTRICT
);

-- ==========================================
-- 6. ITENS DA TRANSAÇÃO (TABELA ASSOCIATIVA N:N)
-- ==========================================
-- Liga uma transação aos galões movimentados nela (entrega ou devolução)
CREATE TABLE ITEM_TRANSACAO (
    Id_transacao INT NOT NULL,
    Id_galao INT NOT NULL,
    Movimento ENUM('entrega', 'devolucao') NOT NULL,
    PRIMARY KEY (Id_transacao, Id_galao), -- Chave primária composta
    -- Se a transação for apagada, os itens vinculados a ela somem juntos
    CONSTRAINT fk_item_transacao FOREIGN KEY (Id_transacao)
        REFERENCES TRANSACAO(Id_transacao) ON DELETE CASCADE,
    CONSTRAINT fk_item_galao FOREIGN KEY (Id_galao)
        REFERENCES GALAO(Id_galao) ON DELETE RESTRICT
);

-- ==========================================
-- DADOS INICIAIS PARA TESTE
-- ==========================================
-- Usuários padrão (senhas: admin -> 'admin', operador -> 'operador')
INSERT INTO USUARIO (Nome, Login, Senha, Perfil) VALUES
('Administrador', 'admin', 'admin', 'ADMIN'),
('Operador Comum', 'operador', 'operador', 'COMUM');

INSERT INTO CLIENTE (Nome, Endereco, Telefone) VALUES
('Maria Silva', 'Rua das Flores, 120', '(19) 99999-1111'),
('Joao Pereira', 'Av. Brasil, 450', '(19) 98888-2222');

INSERT INTO ESTOQUE (Litragem, Data_fabricacao, Data_validade, Quantidade, Ativo) VALUES
('20L', '2026-01-10', '2029-01-10', 50, TRUE),
('10L', '2026-02-01', '2029-02-01', 30, TRUE);

INSERT INTO GALAO (Ativo, Id_cliente, Id_estoque) VALUES
(TRUE, 1, 1),    -- Galão 1 está com a Maria Silva
(TRUE, NULL, 1), -- Galão 2 está no estoque da empresa
(TRUE, NULL, 2); -- Galão 3 está no estoque da empresa