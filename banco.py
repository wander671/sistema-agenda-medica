import sqlite3
import os
from werkzeug.security import generate_password_hash

def conectar():
    """
    Cria uma conexão com o banco de dados SQLite.
    """
    try:
        Base_dir = os.path.dirname(os.path.abspath(__file__))
        caminho_banco = os.path.join(Base_dir, "agenda.db")
        conexao = sqlite3.connect(caminho_banco)
        conexao.row_factory = sqlite3.Row
        return conexao
    except sqlite3.Error as erro:
        print(f"Erro ao conectar ao banco de dados: {erro}")
        return None

def inicializar_banco():
    """
    Cria as tabelas e insere dados iniciais de teste se o banco estiver vazio.
    """
    conexao = conectar()
    if conexao is None:
        return

    cursor = conexao.cursor()

    # 1. Cria a tabela de usuários
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT NOT NULL UNIQUE,
        senha TEXT NOT NULL
    )
    """)

    # 2. Cria a tabela de médicos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        especialidade TEXT NOT NULL
    )
    """)

    # 3. Cria a tabela de pacientes
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pacientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        idade INTEGER NOT NULL
    )
    """)

    # 4. Cria a tabela de consultas (ligando pacientes e médicos)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS consultas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paciente_id INTEGER,
        medico_id INTEGER,
        data TEXT,
        hora TEXT,
        FOREIGN KEY (paciente_id) REFERENCES pacientes (id),
        FOREIGN KEY (medico_id) REFERENCES medicos (id)
    )
    """)

    # 5 Insere o usuário admin com senha criptografada (Hash)
    senha_criptografada = generate_password_hash("123")
    
    cursor.execute("""
    INSERT OR IGNORE INTO usuarios (usuario, senha)
    VALUES (?, ?)
    """, ("admin", senha_criptografada))

    # 6. Insere médicos de teste apenas se a tabela estiver vazia
    cursor.execute("SELECT COUNT(*) FROM medicos")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO medicos (nome, especialidade) VALUES ('Dra. Ana', 'Pediatra')")
        cursor.execute("INSERT INTO medicos (nome, especialidade) VALUES ('Dr. Carlos', 'Cardiologista')")

    # 7. Insere pacientes de teste apenas se a tabela estiver vazia
    cursor.execute("SELECT COUNT(*) FROM pacientes")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO pacientes (nome, idade) VALUES ('João Silva', 30)")
        cursor.execute("INSERT INTO pacientes (nome, idade) VALUES ('Maria Souza', 25)")

    # Salva as alterações e fecha a conexão
    conexao.commit()
    conexao.close()
    print("Banco de dados verificado e inicializado com sucesso!")

def cadastrar_medico(nome, especialidade):
    """
    Insere um novo médico no banco de dados.
    """
    conexao = conectar()
    if conexao is None:
        return False

    try:
        cursor = conexao.cursor()
        cursor.execute("INSERT INTO medicos (nome, especialidade) VALUES (?, ?)", (nome, especialidade))

        conexao.commit()
        return True
    except sqlite3.Error as erro:
        print(f"ERRO ao cadastrar médico: {erro}")
        return False
    finally:
        conexao.close()


def listar_medicos():
    """
    Retorna uma lista de todos os médicos cadastrados no banco de dados.
    """
    conexao = conectar()
    if conexao is None:
        return []
    
    
    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM medicos")
        medicos = cursor.fetchall()
        return medicos
    except sqlite3.Error as erro:
        print(f"ERRO ao listar médicos: {erro}")
        return []
    finally:
        conexao.close()



def cadastrar_paciente(nome, idade):
    """
    Insere um novo paciente no banco de dados.
    """

    conexao = conectar()
    if conexao is None:
        return False

    try:
        cursor = conexao.cursor()
        cursor.execute("INSERT INTO pacientes (nome, idade) VALUES (?, ?)",
                       (nome, idade)
        )
        conexao.commit()
        return True
    except sqlite3.Error as erro:
        print(f"ERRRO ao cadastrar paciente: {erro}")
        conexao.rollback()
        return False
    finally:
        conexao.close()



def listar_pacientes():
    """
    Retorna uma lista de todos os pacientes cadastrados no banco de dados.
    """
    conexao = conectar()
    if conexao is None:
        return []
    
    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT * FROM pacientes")
        pacientes = cursor.fetchall()
        return pacientes
    except sqlite3.Error as erro:
        print(f"ERRO ao listar pacientes: {erro}")
        return []
    finally:
        conexao.close()



def atualizar_medico(medico_id, nome, especialidade):
    """
    Atualiza nome e especialidade de um médico existente no banco de dados.
    """
    conexao = conectar()
    if conexao is None:
        return False

    try:
        cursor = conexao.cursor()
        cursor.execute("UPDATE medicos SET nome = ?, especialidade = ? WHERE id = ?",
                       (nome, especialidade, medico_id))
        conexao.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as erro:
        print(f"ERRO ao atualizar médico: {erro}")
        conexao.rollback()
        return False
    finally:
        conexao.close()



def excluir_medico(medico_id):
    """
    Remove um médico pelo ID, evitando erro se houver consultas vinculadas a ele.
    """
    conexao = conectar()
    if conexao is None:
        return False

    try:
        cursor = conexao.cursor()
        cursor.execute("DELETE FROM medicos WHERE id = ?", (medico_id,))
        conexao.commit()
        return cursor.rowcount > 0
    except sqlite3.IntegrityError:
        print(f"ERRO: Não é possível excluir médico com consultas vinculadas.")
        conexao.rollback()
        return False
    except sqlite3.Error as erro:
        print(f"ERRO ao excluir médico: {erro}")
        conexao.rollback()
        return False
    finally:
        conexao.close()


def atualizar_paciente(paciente_id, nome, idade):
    """
    Atualiza nome e idade de um paciente pelo ID
    """
    conexao = conectar()
    if conexao is None:
        return False

    try:
        cursor = conexao.cursor()
        cursor.execute("UPDATE pacientes SET nome = ?, idade = ? WHERE id = ?", (nome, idade, paciente_id))
        conexao.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as erro:
        print(f"ERRO ao atualizar paciente: {erro}")
        conexao.rollback()
        return False
    finally:
        conexao.close()


def excluir_paciente(paciente_id):
    """
    Remove um paciente pelo ID, evitando erro se houver consultas vinculadas.
    """
    conexao = conectar()
    if conexao is None:
        return False

    try:
        cursor = conexao.cursor()
        # Opcional: se quiser permitir excluir paciente que já tem consulta:
        cursor.execute("DELETE FROM consultas WHERE paciente_id = ?", (paciente_id,))
        cursor.execute("DELETE FROM pacientes WHERE id = ?", (paciente_id,))
        conexao.commit()
        return cursor.rowcount > 0
    except sqlite3.Error as erro:
        print(f"Erro ao excluir paciente: {erro}")
        conexao.rollback()
        return False
    finally:
        conexao.close()



def cadastrar_consulta(paciente_id, medico_id, data, hora):
    """
    Insere uma nova consulta no banco de dados.
    """
    conexao = conectar()
    if conexao is None:
        return False, "ERRO ao conectar ao banco de dados."

    try:
        cursor = conexao.cursor()

        # Verifica se o médico já tem consulta no mesmo dia e horário
        cursor.execute(
            """
             SELECT id FROM consultas
             WHERE medico_id = ? AND data = ? AND hora = ?
            """,
            (medico_id, data, hora)
        )
        conflito = cursor.fetchall()
        if conflito:
            return False, "Este médico já possui consulta agendada nessa data e horá:"

        cursor.execute(
            """
            INSERT INTO consultas (paciente_id, medico_id, data, hora)
            VALUES (?, ?, ?, ?)
            """,
            (paciente_id, medico_id, data, hora)
        )
        conexao.commit()
        return True, "Consulta agendada com sucesso."
    except sqlite3.IntegrityError as erro:
        print(f"Erro de integridade ao cadastra consulta: {erro}")
        conexao.rollback()
        return False, "Paciente ou médico inválido."
    except sqlite3.Erro as erro:
        print(f"Erro ao cadastrar consulta: {erro}")
        conexao.rollback()
        return False, "Erro ao salvar consulta no banco."
    finally:
        conexao.close()




def listar_consultas():
    conexao = conectar()
    if conexao is None:
        return []

    try:
        cursor = conexao.cursor()
        cursor.execute("""
            SELECT
                consultas.id,
                pacientes.nome AS paciente,
                medicos.nome AS medico,
                consultas.data,
                consultas.hora
            FROM consultas
            JOIN pacientes ON consultas.paciente_id = pacientes.id
            JOIN medicos ON consultas.medico_id = medicos.id
            ORDER BY consultas.id DESC
        """)
        return cursor.fetchall()
    except sqlite3.Error as erro:
        print(f"Erro ao listar consultas: {erro}")
        return []
    finally:
        conexao.close()