import os, sqlite3
from datetime import datetime, date
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "taskflow-demo-secret-change-in-production")
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(os.path.dirname(__file__), "taskflow.db"))

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            priority TEXT NOT NULL DEFAULT 'Média' CHECK(priority IN ('Baixa','Média','Alta')),
            status TEXT NOT NULL DEFAULT 'Pendente' CHECK(status IN ('Pendente','Em andamento','Concluída')),
            due_date TEXT,
            created_at TEXT NOT NULL
        )""")
        count = con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        if count == 0:
            samples = [
                ("Definir escopo do projeto", "Documentar objetivo e funcionalidades do MVP.", "Alta", "Concluída", None),
                ("Criar protótipo TaskFlow", "Implementar painel, cadastro e atualização de tarefas.", "Alta", "Em andamento", None),
                ("Revisar documentação", "Conferir requisitos, arquitetura e critérios de aceite.", "Média", "Pendente", None),
            ]
            for t in samples:
                con.execute("INSERT INTO tasks(title,description,priority,status,due_date,created_at) VALUES(?,?,?,?,?,?)",
                            (*t, datetime.now().isoformat(timespec="seconds")))

@app.get("/")
def index():
    q = request.args.get("q","").strip()
    status = request.args.get("status","")
    priority = request.args.get("priority","")
    sql = "SELECT * FROM tasks WHERE 1=1"
    args=[]
    if q:
        sql += " AND (title LIKE ? OR description LIKE ?)"
        args += [f"%{q}%", f"%{q}%"]
    if status in ("Pendente","Em andamento","Concluída"):
        sql += " AND status=?"; args.append(status)
    if priority in ("Baixa","Média","Alta"):
        sql += " AND priority=?"; args.append(priority)
    sql += " ORDER BY CASE priority WHEN 'Alta' THEN 1 WHEN 'Média' THEN 2 ELSE 3 END, due_date IS NULL, due_date, id DESC"
    with db() as con:
        tasks=con.execute(sql,args).fetchall()
        stats = {
            "total": con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0],
            "pending": con.execute("SELECT COUNT(*) FROM tasks WHERE status='Pendente'").fetchone()[0],
            "doing": con.execute("SELECT COUNT(*) FROM tasks WHERE status='Em andamento'").fetchone()[0],
            "done": con.execute("SELECT COUNT(*) FROM tasks WHERE status='Concluída'").fetchone()[0],
        }
    return render_template("index.html", tasks=tasks, stats=stats, q=q, selected_status=status, selected_priority=priority, today=date.today().isoformat())

@app.post("/tasks")
def create_task():
    title=request.form.get("title","").strip()
    if not title:
        flash("O título é obrigatório.", "error")
        return redirect(url_for("index"))
    description=request.form.get("description","").strip()
    priority=request.form.get("priority","Média")
    status=request.form.get("status","Pendente")
    due=request.form.get("due_date") or None
    if priority not in ("Baixa","Média","Alta"): priority="Média"
    if status not in ("Pendente","Em andamento","Concluída"): status="Pendente"
    with db() as con:
        con.execute("INSERT INTO tasks(title,description,priority,status,due_date,created_at) VALUES(?,?,?,?,?,?)",
                    (title,description,priority,status,due,datetime.now().isoformat(timespec="seconds")))
    flash("Tarefa criada com sucesso.", "success")
    return redirect(url_for("index"))

@app.post("/tasks/<int:task_id>/update")
def update_task(task_id):
    status=request.form.get("status","")
    if status not in ("Pendente","Em andamento","Concluída"):
        flash("Status inválido.", "error")
    else:
        with db() as con:
            cur=con.execute("UPDATE tasks SET status=? WHERE id=?", (status,task_id))
        flash("Status atualizado." if cur.rowcount else "Tarefa não encontrada.", "success" if cur.rowcount else "error")
    return redirect(url_for("index"))

@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    with db() as con:
        cur=con.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    flash("Tarefa removida." if cur.rowcount else "Tarefa não encontrada.", "success" if cur.rowcount else "error")
    return redirect(url_for("index"))

@app.get("/health")
def health():
    return jsonify({"status":"ok","application":"TaskFlow"})

@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404

init_db()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
