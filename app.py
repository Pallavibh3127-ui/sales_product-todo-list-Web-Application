from flask import Flask, render_template, request, redirect
from models import db, Task
from ai_logic import predict_priority
from datetime import datetime
from sqlalchemy import text
from threading import Timer
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ---------------- DASHBOARD ---------------- #

@app.route('/')
def dashboard():
    filter_status = request.args.get('status')
    current_date = datetime.today().strftime('%Y-%m-%d')

    # -------- FILTER LOGIC -------- #
    if filter_status == "Completed":
        tasks = Task.query.filter_by(status="Completed").all()

    elif filter_status == "Pending":
        tasks = Task.query.filter_by(status="Pending").all()

    elif filter_status == "Overdue":
        tasks = [
            t for t in Task.query.filter_by(status="Pending").all()
            if t.due_date < current_date
        ]

    else:
        tasks = Task.query.all()

    # -------- ANALYTICS -------- #
    total_tasks = Task.query.count()
    completed_tasks = Task.query.filter_by(status="Completed").count()
    pending_tasks = Task.query.filter_by(status="Pending").count()

    overdue_tasks = len([
        t for t in Task.query.filter_by(status="Pending").all()
        if t.due_date < current_date
    ])


    return render_template(
        'dashboard.html',
        tasks=tasks,
        current_date=current_date,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        overdue_tasks=overdue_tasks
    )


# ---------------- ADD TASK ---------------- #

@app.route('/add', methods=['POST'])
def add_task():
    title = request.form['title']
    task_type = request.form['task_type']
    due_date = request.form['due_date']

    priority = predict_priority(task_type, due_date)

    new_task = Task(
        title=title,
        task_type=task_type,
        due_date=due_date,
        priority=priority,
        status="Pending"
    )

    db.session.add(new_task)
    db.session.commit()

    return redirect('/')


# ---------------- DELETE ---------------- #

@app.route('/delete/<int:id>')
def delete_task(id):
    task = Task.query.get(id)

    if task:
        db.session.delete(task)
        db.session.commit()

    return redirect('/')


# ---------------- SHOW COMPLETED (SQL QUERY) ---------------- #

@app.route('/completed')
def show_completed():
    result = db.session.execute(
        text("SELECT * FROM task WHERE status = 'Completed'")
    )
    tasks = result.fetchall()
    return str(tasks)


# ---------------- COMPLETE TASK ---------------- #

@app.route('/complete/<int:id>')
def complete_task(id):
    task = Task.query.get(id)

    if task:
        task.status = "Completed"
        db.session.commit()

    return redirect('/')

# ---------------- AUTO OPEN BROWSER FUNCTION ---------------- #

def open_browser():
    os.system('start "" "http://127.0.0.1:5000/"')

# ---------------- RUN ---------------- #
if __name__ == "__main__":
    with app.app_context():
         db.create_all()
    
    Timer(1.5, open_browser).start()
    app.run(debug=False, use_reloader=False)
  