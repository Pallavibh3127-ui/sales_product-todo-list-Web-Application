
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    task_type = db.Column(db.String(50))   # sales / product
    priority = db.Column(db.String(20))    # High / Medium / Low
    status = db.Column(db.String(20))      # Pending / Completed
    due_date = db.Column(db.String(20))