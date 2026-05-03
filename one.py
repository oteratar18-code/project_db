from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from passlib.context import CryptContext #«Подключение модуля шифрования паролей»
from typing import Optional
import sqlite3

# 1. Сначала создаем само приложение
app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Разрешает всем сайтам обращаться к твоему API
    allow_methods=["*"],
    allow_headers=["*"],
)

# Создаем "шифровальщика"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# 2. Добавляем функцию-помощник для базы
def get_db():
    conn = sqlite3.connect('sprintum.db')
    conn.row_factory = sqlite3.Row
    return conn
# 3. Реализация валидации входящих данных.
class TaskCreate(BaseModel):
    user_id: int
    title: str
    priority: str = "medium"

# 4. РЕГИСТРАЦИЯ (Чтобы пользователи могли создаваться)
@app.post("/register")
def register(username: str, password: str):
    db = get_db()
    hashed_password = pwd_context.hash(password)
    try:
        db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, hashed_password))
        db.commit()
        return {"message": f"Пользователь {username} создан"}
    except sqlite3.IntegrityError:
        # Это сработает, если username в базе помечен как UNIQUE и он уже есть
        db.close()
        raise HTTPException(status_code=400, detail="Этот логин уже занят. Придумай другой!")
    finally:
        db.close()

# Вход в систему
@app.post("/login")
def login(username: str, password: str):
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    db.close()

    # Проверяем: есть ли такой юзер и подходит ли пароль
    if user and pwd_context.verify(password, user["password_hash"]):
        return {"status": "success", "message": f"Добро пожаловать, {username}!", "user_id": user["id"]}

    raise HTTPException(status_code=401, detail="Неверный логин или пароль")


# 5. ПОЛУЧЕНИЕ ВСЕХ ЗАДАЧ (Чтобы фронтенд мог их показать на экране)
@app.get("/tasks")
def get_tasks(status: Optional[str] = None, priority: Optional[str] = None):
    db = get_db()

    # Базовый запрос: "выбери всё, где 1=1" (1=1 всегда правда, это хитрость для DBA)
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []

    # Если в Swagger ввели статус, добавляем условие в запрос
    if status:
        query += " AND status = ?"
        params.append(status)

    # Если ввели приоритет, добавляем и его
    if priority:
        query += " AND priority = ?"
        params.append(priority)

    tasks = db.execute(query, params).fetchall()
    db.close()
    return [dict(t) for t in tasks]

# 6. СОЗДАНИЕ ЗАДАЧИ (Твой код, чуть улучшенный)
@app.post("/tasks")
def create_task(task: TaskCreate): # Теперь мы ждем объект 'task'
    db = get_db()
    db.execute(
        "INSERT INTO tasks (user_id, title, priority) VALUES (?, ?, ?)",
        (task.user_id, task.title, task.priority)
    )
    db.commit()
    db.close()
    return {"message": "Задача добавлена по всем канонам профи!"}


# 7. ИЗМЕНЕНИЕ СТАТУСА (Чтобы нажать галочку "Выполнено")
@app.patch("/tasks/{task_id}")
def update_task_status(task_id: int, new_status: str):
    db = get_db()
    db.execute("UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id))
    db.commit()
    db.close()
    return {"message": "Статус обновлен"}


# Редактирование текста задачи (Update текста)
@app.patch("/tasks/{task_id}/edit")
def edit_task(task_id: int, new_title: str):
    db = get_db()
    db.execute("UPDATE tasks SET title = ? WHERE id = ?", (new_title, task_id))
    db.commit()
    db.close()
    return {"message": "Название задачи изменено"}

# 8. УДАЛЕНИЕ ЗАДАЧИ (Тот самый Delete из CRUD)
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    db = get_db()
    # Сначала проверяем, есть ли такая задача вообще
    task = db.execute("SELECT id FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if not task:
        db.close()
        # Вместо ошибки 500 выдаем красивую 404
        raise HTTPException(status_code=404, detail=f"Задача №{task_id} не найдена. Удалять нечего!")

    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    db.close()
    return {"message": "Задача успешно удалена"}
