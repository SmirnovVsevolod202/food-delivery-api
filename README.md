# 🍕 Food Delivery API

REST API для сервиса доставки еды, разработанный на Django REST Framework.

---

## Стек технологий

| Библиотека | Версия | Назначение |
|---|---|---|
| Django | 5.0.6 | Основной веб-фреймворк |
| djangorestframework | 3.15.2 | REST API поверх Django |
| djangorestframework-simplejwt | 5.3.1 | JWT-аутентификация |
| drf-spectacular | 0.27.2 | Автогенерация Swagger-документации |
| drf-extensions | 0.7.1 | Кеширование GET-ответов |
| mysqlclient | 2.2.4 | Драйвер для MySQL |

---

## Предметная область

Сервис управляет следующими сущностями:

- **Category** — категории блюд (Пицца, Суши, Бургеры …)
- **Restaurant** — рестораны-партнёры
- **MenuItem** — позиции меню (блюда) с ценой и описанием
- **Order** — заказы клиентов со статусами
- **OrderItem** — позиции внутри заказа
- **Review** — отзывы на рестораны (анонимные и авторизованные)

---

## Эндпоинты API

Все маршруты имеют префикс `/api/v1/`.

### Категории `/api/v1/categories/`

| Метод | URL | Описание |
|---|---|---|
| GET | `/categories/` | Список категорий. Фильтр: `?name=` |
| GET | `/categories/{id}/` | Одна категория |
| POST | `/categories/` | Создать одну (`{}`) или несколько (`[{}, {}]`) |
| PATCH | `/categories/{id}/` | Частичное обновление одной |
| PATCH | `/categories/` | Массовое обновление (массив с `id`) |
| DELETE | `/categories/{id}/` | Удалить одну |
| DELETE | `/categories/?ids=1,2` | Удалить несколько |

### Рестораны `/api/v1/restaurants/`

| Метод | URL | Описание |
|---|---|---|
| GET | `/restaurants/` | Список. Фильтры: `?name=`, `?is_open=true` |
| GET | `/restaurants/{id}/` | Один ресторан |
| POST | `/restaurants/` | Создать один или несколько |
| PATCH | `/restaurants/{id}/` | Частичное обновление |
| PATCH | `/restaurants/` | Массовое обновление |
| DELETE | `/restaurants/{id}/` | Удалить один |
| DELETE | `/restaurants/?ids=1,2` | Удалить несколько |

### Меню `/api/v1/menu-items/`

| Метод | URL | Описание |
|---|---|---|
| GET | `/menu-items/` | Список. Фильтры: `?restaurant_id=`, `?category_id=`, `?name=`, `?is_available=true` |
| GET | `/menu-items/{id}/` | Одно блюдо |
| POST | `/menu-items/` | Создать одно или несколько |
| PATCH | `/menu-items/{id}/` | Частичное обновление |
| PATCH | `/menu-items/` | Массовое обновление |
| DELETE | `/menu-items/{id}/` | Удалить одно |
| DELETE | `/menu-items/?ids=1,2` | Удалить несколько |

### Заказы `/api/v1/orders/`

| Метод | URL | Описание |
|---|---|---|
| GET | `/orders/` | Список. Фильтры: `?status=`, `?restaurant_id=` |
| GET | `/orders/{id}/` | Один заказ со всеми позициями |
| POST | `/orders/` | Создать один или несколько заказов |
| PATCH | `/orders/{id}/` | Обновить статус / адрес |
| PATCH | `/orders/` | Массовое обновление |
| DELETE | `/orders/{id}/` | Удалить заказ |
| DELETE | `/orders/?ids=1,2` | Удалить несколько |

Возможные значения `status`: `pending`, `confirmed`, `cooking`, `delivering`, `delivered`, `cancelled`

### Отзывы `/api/v1/reviews/`

| Метод | URL | Описание |
|---|---|---|
| GET | `/reviews/` | Список. Фильтры: `?restaurant_id=`, `?rating=` |
| GET | `/reviews/{id}/` | Один отзыв |
| POST | `/reviews/` | Оставить отзыв (доступно **анонимно**) |
| PATCH | `/reviews/{id}/` | Обновить (только авторизованным) |
| DELETE | `/reviews/{id}/` | Удалить (только авторизованным) |
| DELETE | `/reviews/?ids=1,2` | Удалить несколько |

### Аутентификация

| Метод | URL | Описание |
|---|---|---|
| POST | `/api/token/` | Получить `access` и `refresh` токены |
| POST | `/api/token/refresh/` | Обновить `access`-токен |

Тело запроса: `{ "username": "...", "password": "..." }`  
Использование: заголовок `Authorization: Bearer <access_token>`

### Документация

| URL | Описание |
|---|---|
| `/api/schema/swagger-ui/` | Интерактивная Swagger UI документация |
| `/api/schema/` | OpenAPI JSON-схема |

---

## Структура проекта

```
food_delivery_api/
├── food_delivery_api/       # Настройки проекта
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── api_v1/                  # Основное приложение
│   ├── models.py            # Модели БД
│   ├── serializers.py       # Сериализаторы
│   ├── views.py             # ViewSet-классы
│   ├── urls.py              # Маршруты приложения
│   ├── permissions.py       # Кастомные разрешения
│   └── admin.py             # Админ-панель
├── db_schema.sql            # SQL-схема для MySQL
├── requirements.txt
├── manage.py
└── README.md
```

---

## Установка и запуск

### 1. Клонировать репозиторий

```bash
git clone https://github.com/<ваш-логин>/food-delivery-api.git
cd food-delivery-api
```

### 2. Создать виртуальное окружение и активировать его

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Создать базу данных MySQL

```bash
mysql -u root -p < db_schema.sql
```

Или вручную в MySQL Workbench:
```sql
CREATE DATABASE food_delivery_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Настроить подключение к БД

В файле `food_delivery_api/settings.py` отредактируйте блок `DATABASES`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'food_delivery_db',
        'USER': 'root',
        'PASSWORD': 'ваш_пароль',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 6. Применить миграции

```bash
python manage.py makemigrations api_v1
python manage.py migrate
```

### 7. Создать суперпользователя (для токенов и админки)

```bash
python manage.py createsuperuser
```

### 8. Запустить сервер

```bash
python manage.py runserver
```

API доступен по адресу: http://127.0.0.1:8000/api/v1/  
Swagger UI: http://127.0.0.1:8000/api/schema/swagger-ui/  
Админ-панель: http://127.0.0.1:8000/admin/
