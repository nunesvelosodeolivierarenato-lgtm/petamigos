-- Banco de Dados PetAmigo
-- Criação das tabelas e inserção de dados

-- Tabela de usuários
CREATE TABLE usuarios (
    cod INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(100) NOT NULL,
    nick_name VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    telefone VARCHAR(15),
    senha VARCHAR(100) NOT NULL,
    data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de categorias
CREATE TABLE categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(50) NOT NULL,
    tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('pet', 'produto', 'servico'))
);

-- Tabela de itens (pets, produtos, serviços)
CREATE TABLE itens (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(100) NOT NULL,
    descricao TEXT,
    imagem VARCHAR(255),
    categoria_id INTEGER,
    tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('pet', 'produto', 'servico')),
    preco DECIMAL(10,2),
    disponivel BOOLEAN DEFAULT 1,
    destaque BOOLEAN DEFAULT 0,
    data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (categoria_id) REFERENCES categorias(id)
);

-- Tabela de curtidas
CREATE TABLE curtidas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    data_curtida DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(cod),
    FOREIGN KEY (item_id) REFERENCES itens(id),
    UNIQUE(usuario_id, item_id)
);

-- Tabela de comentários
CREATE TABLE comentarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    comentario TEXT NOT NULL,
    data_comentario DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(cod),
    FOREIGN KEY (item_id) REFERENCES itens(id)
);

-- Inserção dos usuários do CSV fornecido
INSERT INTO usuarios (cod, nome, nick_name, email, telefone, senha) VALUES
(1, 'Usuario 1', 'user1', 'user1@user.com', '11111111111', 'usuario1111'),
(2, 'Usuario 2', 'user2', 'user2@user.com', '22222222222', 'usuario2222'),
(3, 'Usuario 3', 'user3', 'user3@user.com', '33333333333', 'usuario3333'),
(4, 'Usuario 4', 'user4', 'user4@user.com', '44444444444', 'usuario4444'),
(5, 'Usuario 5', 'user5', 'user5@user.com', '55555555555', 'usuario5555'),
(6, 'Usuario 6', 'user6', 'user6@user.com', '66666666666', 'usuario6666'),
(7, 'Usuario 7', 'user7', 'user7@user.com', '77777777777', 'usuario7777'),
(8, 'Usuario 8', 'user8', 'user8@user.com', '88888888888', 'usuario8888'),
(9, 'Usuario 9', 'user9', 'user9@user.com', '99999999999', 'usuario9999');

-- Inserção de categorias
INSERT INTO categorias (nome, tipo) VALUES
('Cães', 'pet'),
('Gatos', 'pet'),
('Ração', 'produto'),
('Brinquedos', 'produto'),
('Caminhas', 'produto'),
('Banho e Tosa', 'servico'),
('Consulta Veterinária', 'servico');

-- Inserção de pets em destaque
INSERT INTO itens (nome, descricao, imagem, categoria_id, tipo, destaque) VALUES
('Rex - Golden Retriever', 'Golden Retriever carinhoso, 2 anos, vacinado e castrado.', 'https://images.unsplash.com/photo-1552053831-71594a27632d?w=400', 1, 'pet', 1),
('Luna - Labrador', 'Labrador fêmea, muito dócil, ideal para famílias com crianças.', 'https://images.unsplash.com/photo-1518717758536-85ae29035b6d?w=400', 1, 'pet', 1),
('Max - Pastor Alemão', 'Pastor Alemão inteligente e protetor, 3 anos.', 'https://images.unsplash.com/photo-1589941013453-ec89f33b5e95?w=400', 1, 'pet', 1);

-- Inserção de produtos em promoção
INSERT INTO itens (nome, descricao, imagem, categoria_id, tipo, preco, destaque) VALUES
('Ração Premium 15kg', 'Ração premium para cães adultos, rica em proteínas.', 'https://images.unsplash.com/photo-1589924691995-400dc9ecc119?w=400', 3, 'produto', 89.90, 1),
('Brinquedo Kong', 'Brinquedo resistente e interativo para cães.', 'https://images.unsplash.com/photo-1601758228041-f3b2795255f1?w=400', 4, 'produto', 29.90, 1),
('Caminha Ortopédica', 'Caminha ortopédica para pets de grande porte.', 'https://images.unsplash.com/photo-1583337130417-3346a1be7dee?w=400', 5, 'produto', 149.90, 1);

-- Inserção de outros pets (gatos)
INSERT INTO itens (nome, descricao, imagem, categoria_id, tipo) VALUES
('Mia - Siamês', 'Gata siamesa carinhosa, 1 ano, muito brincalhona.', 'https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=400', 2, 'pet'),
('Félix - Persa', 'Gato persa de pelo longo, muito tranquilo e afetuoso.', 'https://images.unsplash.com/photo-1592194996308-7b43878e84a6?w=400', 2, 'pet'),
('Nina - SRD', 'Gatinha sem raça definida, resgatada, muito carinhosa.', 'https://images.unsplash.com/photo-1596854407944-bf87f6fdd49e?w=400', 2, 'pet');

-- Inserção de serviços
INSERT INTO itens (nome, descricao, imagem, categoria_id, tipo, preco) VALUES
('Banho e Tosa Completo', 'Serviço completo de banho e tosa para seu pet.', 'https://images.unsplash.com/photo-1560807707-8cc77767d783?w=400', 6, 'servico', 45.00),
('Consulta Veterinária', 'Consulta completa com veterinário especializado.', 'https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?w=400', 7, 'servico', 80.00),
('Tosa Higiênica', 'Tosa higiênica para manter a saúde do seu pet.', 'https://images.unsplash.com/photo-1560807707-8cc77767d783?w=400', 6, 'servico', 25.00);