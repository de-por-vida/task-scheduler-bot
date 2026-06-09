# 📅 Task Scheduler Bot

Telegram-бот для управления личными задачами с дедлайнами и автоматическими напоминаниями.

## Возможности
- ➕ Добавление задач через удобный пошаговый интерфейс (FSM)
- 📋 Просмотр списка активных задач
- ✅ Отметка задач как выполненных
- 🗑️ Удаление задач
- 📜 Просмотр истории выполненных задач
- ⏰ Напоминания о дедлайне за 1 час
- 💾 Хранение данных в SQLite

---

## Технологии
- Python 3.12+
- Aiogram 3
- Aiosqlite
- Asyncio
- SQLite

---

## Команды
| Команда           | Описание                              |
|-------------------|---------------------------------------|
| `/start`          | Информация о боте                     |
| `/add`            | Добавить новую задачу                 |
| `/list`           | Показать активные задачи              |
| `/done <id>`      | Отметить задачу выполненной           |
| `/delete <id>`    | Удалить задачу                        |
| `/completed`      | История выполненных задач             |
| `/remind`         | Включить уведомления о дедлайнах      |

---

## Скриншоты
### Старт бота
![start](images/screenshots/startMessage.png)

### Добавление задачи
![add](images/screenshots/add-task.png)

### Список активных задач
![list](images/screenshots/tasks-list.png)

### Выполненные задачи
![completed](images/screenshots/completedTasks.png)

---

## Быстрый запуск

```bash
git clone https://github.com/de-por-vida/task-scheduler-bot.git
cd task-scheduler-bot
python -m venv .venv
.venv\Scripts\activate    # Windows
# source .venv/bin/activate   # Linux/macOS

pip install -r requirements.txt

# Создай файл .env с токеном
# BOT_TOKEN=твой_токен

python main.py
