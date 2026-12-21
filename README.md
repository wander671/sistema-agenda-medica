# Agenda Médica

Aplicação web em Flask e SQLite para agendamento de consultas, gestão de médicos e pacientes, busca em tempo real com Tabulator e execução em Docker.

Demo: https://sistema-agenda-medica.onrender.com (teste: `admin` / `123`)

## O que faz

- Autenticação por sessão com hash de senha (`werkzeug.security`) e páginas de erro `404`/`500`.
- CRUD de médicos (`/medicos`) e pacientes (`/pacientes`) com edição e exclusão.
- Cadastro de consultas (`/consultas`) ligando médico e paciente, com bloqueio de conflito de horário para o mesmo médico.
- Dashboard com Tabulator, filtro por paciente/médico e exclusão via `DELETE /api/consultas/<id>`.
- Rotas de consulta a API externa com `requests` e tratamento de exceções.

## Stack

Python, Flask, SQLite, Jinja2, Tabulator, Requests, Docker e Docker Compose.

## Como rodar

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py