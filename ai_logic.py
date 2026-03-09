from datetime import datetime

def predict_priority(task_type, due_date):
    today = datetime.today()
    due = datetime.strptime(due_date, "%Y-%m-%d")
    days_left = (due - today).days

    if task_type == "sales" and days_left <= 2:
        return "High"
    elif task_type == "product" and days_left <= 5:
        return "Medium"
    else:
        return "Low"