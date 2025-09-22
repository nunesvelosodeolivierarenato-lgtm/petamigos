from flask import Flask, request, jsonify, session
from flask_cors import CORS
import sqlite3
import hashlib
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'petamigo_secret_key_2024'
CORS(app, supports_credentials=True)

DATABASE = 'petamigo.db'

def init_db():
    """Inicializa o banco de dados"""
    conn = sqlite3.connect(DATABASE)
    # Lê e executa o script SQL
    with open('petamigo.sql', 'r', encoding='utf-8') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

def get_db_connection():
    """Conecta ao banco de dados"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    """
    Gera hash MD5 para senha (em produção, use bcrypt ou argon2).
    """

    return hashlib.md5(password.encode('utf-8')).hexdigest()

@app.route('/api/login', methods=['POST'])
def login():
    """Endpoint de login"""
    try:
        data = request.json or {}
        email = data.get('email', '').strip()
        senha = data.get('senha', '').strip()

        if not email or not senha:
            return jsonify({'success': False, 'message': 'Email e senha são obrigatórios'}), 400

        senha_hash = hash_password(senha)
        conn = get_db_connection()
        user = conn.execute(
            'SELECT cod, nome, nick_name, email FROM usuarios WHERE email = ? AND senha = ?',
            (email, senha_hash)
        ).fetchone()
        conn.close()

        if user:
            session['user_id'] = user['cod']
            session['user_name'] = user['nome']
            session['user_nick'] = user['nick_name']
            return jsonify({
                'success': True,
                'message': 'Login realizado com sucesso',
                'user': {
                    'id': user['cod'],
                    'nome': user['nome'],
                    'nick_name': user['nick_name'],
                    'email': user['email']
                }
            })
        else:
            return jsonify({'success': False, 'message': 'Credenciais inválidas'}), 401
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro no servidor: {str(e)}'}), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    """Endpoint de logout de usuário."""
    session.clear()
    return jsonify({'success': True, 'message': 'Logout realizado com sucesso'})

@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    """Verifica se o usuário está autenticado."""
    if 'user_id' in session:
        return jsonify({
            'authenticated': True,
            'user': {
                'id': session['user_id'],
                'nome': session['user_name'],
                'nick_name': session['user_nick']
            }
        })
    return jsonify({'authenticated': False})

@app.route('/api/itens', methods=['GET'])
def get_itens():
    """Busca todos os itens com contadores de curtidas e comentários"""
    try:
        conn = get_db_connection()
        
        # Query para buscar itens com contadores
        itens = conn.execute('''
            SELECT i.*, c.nome as categoria_nome,
                   COUNT(DISTINCT cu.id) as total_curtidas,
                   COUNT(DISTINCT co.id) as total_comentarios
            FROM itens i
            LEFT JOIN categorias c ON i.categoria_id = c.id
            LEFT JOIN curtidas cu ON i.id = cu.item_id
            LEFT JOIN comentarios co ON i.id = co.item_id
            WHERE i.disponivel = 1
            GROUP BY i.id
            ORDER BY i.destaque DESC, i.data_criacao DESC
        ''').fetchall()
        
        # Verificar curtidas do usuário logado
        user_likes = []
        if 'user_id' in session:
            user_likes = conn.execute(
                'SELECT item_id FROM curtidas WHERE usuario_id = ?',
                (session['user_id'],)
            ).fetchall()
            user_likes = [row['item_id'] for row in user_likes]
        
        conn.close()
        
        # Formatar resposta
        itens_list = []
        for item in itens:
            item_dict = dict(item)
            item_dict['user_liked'] = item['id'] in user_likes
            itens_list.append(item_dict)
        
        return jsonify({'success': True, 'itens': itens_list})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro ao buscar itens: {str(e)}'}), 500

@app.route('/api/curtir', methods=['POST'])
def curtir_item():
    """Curtir ou descurtir um item"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Usuário não logado'}), 401
    
    try:
        data = request.json
        item_id = data.get('item_id')
        
        if not item_id:
            return jsonify({'success': False, 'message': 'ID do item é obrigatório'}), 400
        
        conn = get_db_connection()
        
        # Verificar se já curtiu
        existing_like = conn.execute(
            'SELECT id FROM curtidas WHERE usuario_id = ? AND item_id = ?',
            (session['user_id'], item_id)
        ).fetchone()
        
        if existing_like:
            # Remover curtida
            conn.execute(
                'DELETE FROM curtidas WHERE usuario_id = ? AND item_id = ?',
                (session['user_id'], item_id)
            )
            liked = False
        else:
            # Adicionar curtida
            conn.execute(
                'INSERT INTO curtidas (usuario_id, item_id) VALUES (?, ?)',
                (session['user_id'], item_id)
            )
            liked = True
        
        conn.commit()
        
        # Buscar total de curtidas atualizado
        total_curtidas = conn.execute(
            'SELECT COUNT(*) as count FROM curtidas WHERE item_id = ?',
            (item_id,)
        ).fetchone()['count']
        
        conn.close()
        
        return jsonify({
            'success': True,
            'liked': liked,
            'total_curtidas': total_curtidas,
            'message': 'Curtida atualizada'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro ao curtir: {str(e)}'}), 500

@app.route('/api/comentar', methods=['POST'])
def comentar_item():
    """Adicionar comentário a um item"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Usuário não logado'}), 401
    
    try:
        data = request.json
        item_id = data.get('item_id')
        comentario = data.get('comentario', '').strip()
        
        if not item_id:
            return jsonify({'success': False, 'message': 'ID do item é obrigatório'}), 400
        
        if len(comentario) < 3:
            return jsonify({'success': False, 'message': 'Comentário deve ter pelo menos 3 caracteres'}), 400
        
        conn = get_db_connection()
        
        # Inserir comentário
        conn.execute(
            'INSERT INTO comentarios (usuario_id, item_id, comentario) VALUES (?, ?, ?)',
            (session['user_id'], item_id, comentario)
        )
        conn.commit()
        
        # Buscar total de comentários atualizado
        total_comentarios = conn.execute(
            'SELECT COUNT(*) as count FROM comentarios WHERE item_id = ?',
            (item_id,)
        ).fetchone()['count']
        
        conn.close()
        
        return jsonify({
            'success': True,
            'total_comentarios': total_comentarios,
            'message': 'Comentário adicionado com sucesso'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro ao comentar: {str(e)}'}), 500

@app.route('/api/comentarios/<int:item_id>', methods=['GET'])
def get_comentarios(item_id):
    """Buscar comentários de um item"""
    try:
        conn = get_db_connection()
        
        comentarios = conn.execute('''
            SELECT c.comentario, c.data_comentario, u.nick_name
            FROM comentarios c
            JOIN usuarios u ON c.usuario_id = u.cod
            WHERE c.item_id = ?
            ORDER BY c.data_comentario DESC
        ''', (item_id,)).fetchall()
        
        conn.close()
        
        comentarios_list = []
        for comentario in comentarios:
            comentarios_list.append({
                'comentario': comentario['comentario'],
                'data_comentario': comentario['data_comentario'],
                'nick_name': comentario['nick_name']
            })
        
        return jsonify({'success': True, 'comentarios': comentarios_list})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro ao buscar comentários: {str(e)}'}), 500

@app.route('/api/item/<int:item_id>', methods=['GET'])
def get_item_details(item_id):
    """Buscar detalhes de um item específico"""
    try:
        conn = get_db_connection()
        
        item = conn.execute('''
            SELECT i.*, c.nome as categoria_nome,
                   COUNT(DISTINCT cu.id) as total_curtidas,
                   COUNT(DISTINCT co.id) as total_comentarios
            FROM itens i
            LEFT JOIN categorias c ON i.categoria_id = c.id
            LEFT JOIN curtidas cu ON i.id = cu.item_id
            LEFT JOIN comentarios co ON i.id = co.item_id
            WHERE i.id = ?
            GROUP BY i.id
        ''', (item_id,)).fetchone()
        
        if not item:
            return jsonify({'success': False, 'message': 'Item não encontrado'}), 404
        
        # Verificar se usuário curtiu
        user_liked = False
        if 'user_id' in session:
            like_check = conn.execute(
                'SELECT id FROM curtidas WHERE usuario_id = ? AND item_id = ?',
                (session['user_id'], item_id)
            ).fetchone()
            user_liked = like_check is not None
        
        conn.close()
        
        item_dict = dict(item)
        item_dict['user_liked'] = user_liked
        
        return jsonify({'success': True, 'item': item_dict})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro ao buscar item: {str(e)}'}), 500

@app.route('/api/cadastrar', methods=['POST'])
def cadastrar():
    """Endpoint para cadastro de novo usuário"""
    try:
        data = request.json or {}
        nome = data.get('nome', '').strip()
        nick_name = data.get('nick_name', '').strip()
        email = data.get('email', '').strip().lower()
        senha = data.get('senha', '').strip()

        if not nome or not nick_name or not email or not senha:
            return jsonify({'success': False, 'message': 'Todos os campos são obrigatórios.'}), 400

        conn = get_db_connection()
        # Verifica se já existe usuário com o mesmo e-mail
        existing = conn.execute('SELECT cod FROM usuarios WHERE email = ?', (email,)).fetchone()
        if existing:
            conn.close()
            return jsonify({'success': False, 'message': 'E-mail já cadastrado.'}), 409

        senha_hash = hash_password(senha)
        conn.execute(
            'INSERT INTO usuarios (nome, nick_name, email, senha) VALUES (?, ?, ?, ?)',
            (nome, nick_name, email, senha_hash)
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Usuário cadastrado com sucesso!'}), 201
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro ao cadastrar: {str(e)}'}), 500

if __name__ == '__main__':
    # Criar banco de dados se não existir
    if not os.path.exists(DATABASE):
        init_db()
    
    app.run(debug=True, port=5000)