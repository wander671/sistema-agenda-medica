from flask import Flask, render_template, request, session, redirect, jsonify, url_for
from banco import conectar, inicializar_banco, cadastrar_medico, listar_medicos, cadastrar_paciente, listar_pacientes, atualizar_paciente, excluir_paciente, atualizar_medico, excluir_medico, cadastrar_consulta,      listar_consultas
from werkzeug.security import generate_password_hash, check_password_hash
import requests
import sqlite3

app = Flask(__name__)
# Chave usada para proteger a sessão
app.secret_key = "123456"

# CHAMA A INICIALIZAÇÃO DO BANCO AUTOMATICAMENTE AO SUBIR A APLICAÇÃO
inicializar_banco()

# Define a rota principal (raiz) do sistema
@app.route("/")
def inicio():
    return render_template("login.html")



# Rota que aceita exibições de página (GET) e envios de formulário (POST)
@app.route("/login", methods=["POST"])
def login():

    # Recebe os dados do formulário
    usuario_digitado = request.form.get('usuario')
    senha_digitada = request.form.get('senha')

    # Abre a conexão com o banco de dados
    conexao = conectar()
    cursor = conexao.cursor()

    # Busca o usuário no banco de dados
    cursor.execute("SELECT * FROM usuarios WHERE usuario = ?", (usuario_digitado,))
    usuario_banco = cursor.fetchone()
    conexao.close()

    # Verifica se o usuário existe e se a senha está correta
    if usuario_banco and check_password_hash(usuario_banco["senha"], senha_digitada):
        # Armazena o usuário na sessão
        session["usuario"] = usuario_banco["usuario"]
        return redirect(url_for("dashboard")) # Redireciona para o dashboard
    else:
        # Retorna para a página de login com uma mensagem de erro
        return render_template("login.html", erro="Usuário ou senha incorretos.")



# Define a rota da API para consultar as consultas médicas
@app.route("/api/consultas")
def api_consultas():

    try:

        # Recebe o termo de busca pela URL
        busca = request.args.get("busca", "").strip()

        # Abre a conexão com o banco de dados
        conexao = conectar()

        # Verifica se a conexão foi criada corretamente
        if conexao is None:
            return jsonify({
                "erro": "Não foi possível conectar ao banco de dados."
            }), 500

        # Cria o cursor para executar comandos SQL
        cursor = conexao.cursor()

        # Se existe um termo de busca
        if busca:

            print("Busca recebida:", busca)

            # Adiciona % para permitir encontrar o termo em qualquer parte do nome
            termo = f"%{busca}%"

            # Busca pelo nome do paciente OU pelo nome do médico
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
                WHERE pacientes.nome LIKE ?
                    OR medicos.nome LIKE ?
            """, (termo, termo))

        # Se não existe termo de busca
        else:

            print("Busca vazia: exibindo todas as consultas")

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
            """)

        # Pega todos os resultados encontrados
        consultas = cursor.fetchall()

        # Cria uma lista para armazenar os resultados
        resultado = []

        # Percorre cada consulta encontrada
        for consulta in consultas:

            resultado.append({
                "id": consulta[0],
                "paciente": consulta[1],
                "medico": consulta[2],
                "data": consulta[3],
                "hora": consulta[4]
            })

        # Retorna os dados da API em formato JSON
        return jsonify(resultado)

    except sqlite3.Error as erro:

        # Exibe o erro no terminal
        print(f"Erro no banco de dados: {erro}")

        # Retorna uma mensagem amigável para a API
        return jsonify({
            "erro": "Ocorreu um erro ao consultar o banco de dados."
        }), 500

    finally:

        # Fecha a conexão com o banco, caso ela tenha sido aberta
        if "conexao" in locals() and conexao is not None:
            conexao.close()



# Define a rota HTTP DELETE para excluir uma consulta específica pelo ID via URL
@app.route("/api/consultas/<int:id>", methods=["DELETE"])
def excluir_consulta(id):

    conexao = None

    try:

        # Abre a conexão com o banco de dados
        conexao = conectar()

        # Verifica se a conexão foi criada corretamente
        if conexao is None:
            return jsonify({
                "erro": "Não foi possível conectar ao banco de dados."
            }), 500

        # Cria o cursor para executar comandos SQL
        cursor = conexao.cursor()

        # Exclui a consulta pelo ID
        cursor.execute(
            "DELETE FROM consultas WHERE id = ?",
            (id,)
        )

        # Confirma a alteração no banco
        conexao.commit()

        # Verifica se alguma consulta foi excluída
        if cursor.rowcount == 0:
            return jsonify({
                "erro": "Consulta não encontrada"
            }), 404

        # Retorna mensagem de sucesso
        return jsonify({
            "mensagem": "Consulta excluída com sucesso!",
            "id": id
        }), 200

    except sqlite3.Error as erro:

        # Desfaz a operação caso ocorra algum erro
        if conexao:
            conexao.rollback()

        # Mostra o erro no terminal
        print(f"Erro ao excluir consulta: {erro}")

        # Retorna uma mensagem amigável
        return jsonify({
            "erro": "Ocorreu um erro ao excluir a consulta."
        }), 500

    finally:

        # Fecha a conexão com o banco
        if conexao:
            conexao.close()


# Define a rota para acessar a página do dashboard
@app.route("/dashboard")
def dashboard():

    # Verifica se existe um usuário logado
    if "usuario" not in session:
        return redirect(url_for("inicio"))

    return render_template("dashboard.html", usuario=session["usuario"])



# Define a rota para o encerramento da sessão do usuário
@app.route("/logout", methods=["GET", "POST"])
def logout():

    # Remove o usuário da sessão para deslogar
    session.pop("usuario", None)

    # Volta para o login
    return redirect(url_for("inicio"))


# Define a rota '/usuarios-api' e associa à função abaixo
@app.route("/usuarios-api")
def usuarios_api():
    url = "https://jsonplaceholder.typicode.com/users"

    resposta = requests.get(url)

    dados = resposta.json()

    return jsonify(dados)


# A rota aceita um parâmetro dinâmico 'id' do tipo inteiro via URL
@app.route("/usuario-api/<int:id>")
def usuario_api(id):
    url = f"https://jsonplaceholder.typicode.com/users/{id}"

    try:
        resposta = requests.get(url, timeout=5)

        if resposta.status_code == 404:
            return jsonify({"erro": "Usuário não encontrado"}), 404

        dados = resposta.json()

        return jsonify(dados)

    except requests.RequestException:
        return jsonify({"erro": "Erro ao acessar a API externa"}), 500


# Tratamento global para páginas não encontradas
@app.errorhandler(404)
def pagina_nao_encontrada(erro):
    return render_template("404.html"), 404

# Tratamento global para erros internos do servidor
@app.errorhandler(500)
def erro_interno_servidor(erro):
    return render_template("500.html"), 500


# Rota para listar e cadastrar médicos
@app.route("/medicos", methods=["GET", "POST"])
def medicos():
    # Verifica se o usuário está logado na sessão
    if "usuario" not in session:
        return redirect(url_for("login"))

    # Se o formulário foi enviado via POST (Cadastrar novo médico)
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        especialidade = request.form.get("especialidade", "").strip()

       # valida se os campos não estão vazios
        if nome and especialidade:
          cadastrar_medico(nome, especialidade)
          return redirect(url_for("medicos"))  # Redireciona para a mesma página para atualizar a lista

    # Em requisições GET (ou se faltar dado no POST), carrega a lista atualizada de médicos do banco de dados    
    lista_medicos = listar_medicos()
    return render_template("medicos.html", medicos=lista_medicos, usuario=session["usuario"])


# Rota para listar e cadastrar pacientes
@app.route("/pacientes", methods=["GET", "POST"])
def pacientes():
    # Exige usuário autenticado antes de acessar ou cadastrar pacientes
    if "usuario" not in session:
        return redirect(url_for("inicio"))

    # Processa o envio do formulário de novo paciente (método POST)
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        idade_raw = request.form.get("idade", "").strip()

        # Valida nome não vazio e converte idade para inteiro positivo
        if nome and idade_raw.isdigit():
            idade = int(idade_raw)
            if idade > 0:
                cadastrar_paciente(nome, idade)
                return redirect(url_for("pacientes")) 

    # Carrega a lista de pacientes para exibir no template
    lista_pacientes = listar_pacientes()
    return render_template("pacientes.html", pacientes=lista_pacientes,
                           usuario=session["usuario"])



# Rota para editar medicos
@app.route("/medicos/<int:medico_id>/editar", methods=["POST"])
def editar_medico(medico_id):
    if "usuario" not in session:
        return redirect(url_for("inicio"))

    nome = request.form.get("nome", "").strip()
    especialidade = request.form.get("especialidade", "").strip()

    if nome and especialidade:
        atualizar_medico(medico_id, nome, especialidade)

    return redirect(url_for("medicos"))


# Rota para excluir médicos
@app.route("/medicos/<int:medico_id>/excluir", methods=["POST"])
def remover_medico(medico_id):
    if "usuario" not in session:
        return redirect(url_for("inicio"))

    excluir_medico(medico_id)
    return redirect(url_for("medicos"))


# Rota para editar pacientes
@app.route("/pacientes/<int:paciente_id>/editar", methods=["POST"])
def editar_paciente(paciente_id):
    if "usuario" not in session:
        return redirect(url_for("inicio"))

    nome = request.form.get("nome", "").strip()
    idade_raw = request.form.get("idade", "").strip()

    if nome and idade_raw.isdigit():
        idade = int(idade_raw)
        if idade > 0:
            atualizar_paciente(paciente_id, nome, idade)

    return redirect(url_for("pacientes"))


# Rota para excluir pacientes
@app.route("/pacientes/<int:paciente_id>/excluir", methods=["POST"])
def remover_paciente(paciente_id):
    if "usuario" not in session:
        return redirect(url_for("inicio"))

    excluir_paciente(paciente_id)
    return redirect(url_for("pacientes"))



# Rota para listar e cadastrar consultas
@app.route("/consultas", methods=["GET", "POST"])
def consultas():
    if "usuario" not in session:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        paciente_id_raw = request.form.get("paciente_id", "").strip()
        medico_id_raw = request.form.get("medico_id", "").strip()
        data = request.form.get("data", "").strip()
        hora = request.form.get("hora", "").strip()

        if paciente_id_raw.isdigit() and medico_id_raw.isdigit() and data and hora:
            ok, mensagem = cadastrar_consulta(
                int(paciente_id_raw), int(medico_id_raw), data, hora
            )
            if not ok:
                return render_template(
                    "consultas.html",
                    consultas=listar_consultas(),
                    pacientes=listar_pacientes(),
                    medicos=listar_medicos(),
                    usuario=session["usuario"],
                    erro=mensagem
                )
            return redirect(url_for("consultas"))
    
    lista_pacientes = listar_pacientes()
    lista_medicos = listar_medicos()

    conexao = conectar()
    cursor = conexao.cursor()
    cursor.execute("""
        SELECT consultas.id, pacientes.nome AS paciente, medicos.nome AS medico, consultas.data, consultas.hora
        FROM consultas
        JOIN pacientes ON consultas.paciente_id = pacientes.id
        JOIN medicos ON consultas.medico_id = medicos.id
        ORDER BY consultas.id DESC
    """)
    lista_consultas = cursor.fetchall()
    conexao.close()

    return render_template("consultas.html", consultas=lista_consultas, pacientes=lista_pacientes, medicos=lista_medicos, usuario=session["usuario"])
                



# Verifica se este arquivo de código está sendo executado diretamente pelo terminal
# (ou seja, se você não está apenas importando ele dentro de outro arquivo)
if __name__ == "__main__":

    # Permite que o Flask aceite conexões vindas de fora do container.
    # mantém nossa aplicação na porta padrão que já colocamos no Dockerfile
    app.run(host="0.0.0.0", port=5000, debug=True)