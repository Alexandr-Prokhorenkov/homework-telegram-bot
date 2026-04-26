# 📚 Telegram Bot для изучения английских слов

Телеграм-бот для тренировки английских слов с использованием карточек.  
Слова и переводы хранятся в базе данных PostgreSQL.

---

## 🚀 Возможности

- 📖 Показ карточек со словами
- ✅ Проверка правильности ответа
- ➕ Добавление новых слов
- ❌ Удаление слов
- 🔄 Случайная выдача слов из базы данных

---

## 🛠️ Стек технологий

- Python 3.10+
- PostgreSQL
- SQLAlchemy
- pyTelegramBotAPI

---

## 📦 Установка

### 1. Клонировать проект

```bash
git clone <repo_url>
cd <project_folder>
```
### 2. Установить зависимости
```bash
pip install -r requirements.txt
```
Если файла нет:
```bash
pip install pyTelegramBotAPI sqlalchemy psycopg2-binary python-dotenv
```
## 🗄️ Настройка базы данных

### 1. Создать базу данных
```bash
createdb translater_db
```
### 2. Настроить переменные окружения

В файле main.py настроить свои зависимости

```bash
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=translater_db
token_bot=your_telegram_bot_token
```

### 3. Запуск

```bash
python main.py
```

### 4. Использование бота
Команды
```bash
/start или /cards — начать работу
```
