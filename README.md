# Онлайн-дневники и журналы (Django)

Веб-сервис для школы с HTML-интерфейсом и REST API на Django + DRF.

## Стек
- Python 3.10+
- Django 4.2+
- Django REST Framework
- PostgreSQL (в тестах автоматически используется SQLite)

## Установка
1. Создайте и активируйте виртуальное окружение.
2. Установите зависимости:
   - `pip install -r requirements.txt`
3. Создайте `.env` по примеру `.env.example`.

## Запуск
1. Выполните миграции:
   - `python manage.py makemigrations`
   - `python manage.py migrate`
2. Создайте администратора:
   - `python manage.py createsuperuser`
3. Соберите статику:
   - `python manage.py collectstatic`
4. Запустите сервер:
   - `python manage.py runserver`

## API
- `/api/schedule/`
- `/api/grades/`
- `/api/homework/`
- `/api/attendance/`
- `/api/subjects/`
- `/api/groups/`

## Роли
- Администратор: полный доступ.
- Преподаватель: CRUD по своим предметам/группам.
- Ученик: только чтение личных данных.
- Родитель: только чтение данных привязанного ученика.

## Тесты
- Запуск: `python manage.py test`

## Архитектура (MVC в терминах Django MVT)
- `models.py` = Model
- `views.py` = Controller
- `templates/` = View
