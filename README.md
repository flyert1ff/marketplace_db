# База данных и веб-приложение маркетплейса

Курсовая работа по дисциплине «Базы данных».

## Стек технологий
- Python 3.12
- Django 5.1.4 (Django ORM)
- PostgreSQL 16
- Docker & Docker Compose

## Быстрый старт (в разработке)
1. Скопировать `.env.example` в `.env` и заполнить переменные.
2. Поднять БД: `docker compose up -d`
3. Установить зависимости: `pip install -r requirements.txt`
4. Применить миграции: `python manage.py migrate`