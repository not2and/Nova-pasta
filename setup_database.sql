-- Criar banco de dados
CREATE DATABASE IF NOT EXISTS biblioteca;

-- Usar o banco
USE biblioteca;

-- Criar tabela de livros
CREATE TABLE IF NOT EXISTS livro (
    id INT AUTO_INCREMENT PRIMARY KEY,
    isbn VARCHAR(13) NOT NULL UNIQUE,
    titulo VARCHAR(200) NOT NULL,
    autor VARCHAR(100) NOT NULL,
    categoria VARCHAR(50),
    ano_publicacao INT,
    disponivel BOOLEAN DEFAULT TRUE,
    data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Criar usuário
CREATE USER IF NOT EXISTS 'biblioteca_user'@'localhost' IDENTIFIED BY 'senha123';

-- Conceder privilégios
GRANT ALL PRIVILEGES ON biblioteca.* TO 'biblioteca_user'@'localhost';
FLUSH PRIVILEGES;

-- Inserir dados de exemplo
INSERT IGNORE INTO livro (isbn, titulo, autor, categoria, ano_publicacao) VALUES
('9788535902775', 'Dom Casmurro', 'Machado de Assis', 'Literatura Brasileira', 1899),
('9788571640953', 'O Cortiço', 'Aluísio Azevedo', 'Literatura Brasileira', 1890),
('9788572327892', '1984', 'George Orwell', 'Ficção Científica', 1949),
('9788594318747', 'O Hobbit', 'J.R.R. Tolkien', 'Fantasia', 1937),
('9786555523057', 'Harry Potter e a Pedra Filosofal', 'J.K. Rowling', 'Fantasia', 1997);