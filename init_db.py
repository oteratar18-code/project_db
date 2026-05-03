import sqlite3

def init_database():
    # Создаем подключение к базе (файл sprintum.db создастся сам)
    connection = sqlite3.connect('sprintum.db')
    cursor = connection.cursor()
    print("Создаю таблицы...")

    # 1. Создаем таблицу пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
    # 2. Создаем таблицу задач
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title VARCHAR(100) NOT NULL,
            description TEXT,
            status VARCHAR(20) DEFAULT 'todo', -- может быть 'todo', 'in_progress', 'done'
            priority VARCHAR(10) DEFAULT 'medium', -- 'low', 'medium', 'high'
            due_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
        ''')
    # Сохраняем изменения и закрываем соединение
    connection.commit()
    connection.close()
    print("База данных 'sprintum.db' успешно создана и настроена!")


if __name__ == "__main__":
    init_database()
