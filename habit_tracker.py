"""Funciones compartidas para guardar y resumir el seguimiento."""

import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TASKS_FILE = BASE_DIR / "tasks.csv"
HABITS_FILE = BASE_DIR / "habits.csv"


def load_tasks():
    """Lee tareas y estados; acepta archivos antiguos sin estado."""
    try:
        with open(TASKS_FILE, "r", newline="", encoding="utf-8") as file:
            tasks = []
            for row in csv.reader(file):
                if row:
                    tasks.append({
                        "name": row[0],
                        "done": len(row) > 1 and row[1] == "1",
                    })
            return tasks
    except FileNotFoundError:
        return []


def save_tasks(task_list):
    """Guarda el nombre y estado de cada tarea."""
    with open(TASKS_FILE, "w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(
            [[task["name"], int(task["done"])] for task in task_list]
        )


def load_habits():
    """Lee hábitos y recupera filas del formato antiguo."""
    habit_list = []
    weekly_history = []
    try:
        with open(HABITS_FILE, "r", newline="", encoding="utf-8") as file:
            for row in csv.reader(file):
                try:
                    if len(row) == 10:
                        habit = {
                            "name": row[0],
                            "goal": int(row[1]),
                            "completed": int(row[2]),
                        }
                        history = [int(value) for value in row[3:10]]
                    elif len(row) == 3:
                        habit = {
                            "name": row[0],
                            "goal": int(row[1]),
                            "completed": int(row[2]),
                        }
                        history = [0] * 7
                    else:
                        continue
                    if habit["goal"] < 1 or any(value not in (0, 1) for value in history):
                        continue
                    habit_list.append(habit)
                    weekly_history.append(history)
                except (ValueError, IndexError):
                    continue
    except FileNotFoundError:
        pass
    return habit_list, weekly_history


def save_habits(habit_list, weekly_history):
    """Guarda cada hábito y sus siete registros semanales."""
    with open(HABITS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        for habit, history in zip(habit_list, weekly_history):
            writer.writerow(
                [habit["name"], habit["goal"], habit["completed"]] + history
            )


def progress_table(habit_list, weekly_history):
    """Devuelve una tabla pandas con el progreso semanal."""
    import pandas as pd

    rows = []
    for habit, history in zip(habit_list, weekly_history):
        done = sum(history)
        rows.append({
            "Hábito": habit["name"],
            "Meta": habit["goal"],
            "Completados": done,
            "Progreso %": round(min(done / habit["goal"] * 100, 100), 2),
            "Total histórico": habit["completed"],
        })
    return pd.DataFrame(rows)


def progress_summary(task_list, habit_list, weekly_history):
    """Calcula por separado los porcentajes de tareas y metas con pandas."""
    import pandas as pd

    task_total = len(task_list)
    task_done = sum(task["done"] for task in task_list)
    goal_total = sum(habit["goal"] for habit in habit_list)
    goal_done = sum(
        min(sum(history), habit["goal"])
        for habit, history in zip(habit_list, weekly_history)
    )
    return pd.DataFrame([
        {
            "tipo": "Tareas",
            "completadas": task_done,
            "total": task_total,
            "progreso": task_done / task_total if task_total else 0,
        },
        {
            "tipo": "Metas",
            "completadas": goal_done,
            "total": goal_total,
            "progreso": goal_done / goal_total if goal_total else 0,
        },
    ])
