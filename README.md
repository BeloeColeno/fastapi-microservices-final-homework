# Финальный проект: ToDo и Short URL

В проекте реализованы два независимых микросервиса на FastAPI:

- **ToDo** — создание, просмотр, изменение и удаление задач (`todo_app/`).
- **Short URL** — создание коротких ссылок, перенаправление и просмотр информации (`shorturl_app/`).

В обоих сервисах используется SQLite. Таблицы создаются при запуске. Для контейнеров файлы баз размещаются в `/app/data` и сохраняются в именованных Docker-томах.

## Состав проекта

- `todo_app/main.py`, `todo_app/requirements.txt`, `todo_app/Dockerfile`
- `shorturl_app/main.py`, `shorturl_app/requirements.txt`, `shorturl_app/Dockerfile`
- `project_guide.ipynb` — запуск сервисов и интерактивная проверка API.

## Результат реализации и проверки

- Реализованы все требуемые маршруты обоих сервисов; Swagger UI доступен по `/docs`.
- Локально проверены CRUD-операции ToDo, создание короткой ссылки, статистика и HTTP-редирект.
- Собраны Docker-образы обоих сервисов.
- Проверено сохранение SQLite-данных при пересоздании контейнера с тем же именованным томом.

## Скриншоты проверки

<details>
<summary>Swagger-документация обоих сервисов</summary>

**ToDo**

![Swagger-документация ToDo](docs/screenshots/01-todo-docs.png)

**Short URL**

![Swagger-документация Short URL](docs/screenshots/02-shorturl-docs.png)

</details>

<details>
<summary>Доступность документации и результаты API-тестов</summary>

**Ответы `/docs` и `/openapi.json`**

![Проверка Swagger и OpenAPI](docs/screenshots/03-docs-openapi-check.png)

**Проверка ToDo**

![Результат проверки API ToDo](docs/screenshots/04-todo-api-check.png)

**Проверка Short URL**

![Результат проверки API Short URL](docs/screenshots/05-shorturl-api-check.png)

</details>

<details>
<summary>Сохранение данных после перезапуска Docker-контейнеров</summary>

Запись создавалась через API. После перезапуска контейнера данные повторно проверялись через API с подключённым именованным томом.

**ToDo: создание задачи**

![Создание задачи ToDo](docs/screenshots/06-todo-create.png)

**ToDo: задача доступна после перезапуска контейнера**

![Задача ToDo после перезапуска](docs/screenshots/07-todo-after-restart.png)

**Short URL: создание ссылки**

![Создание короткой ссылки](docs/screenshots/08-shorturl-create.png)

**Short URL: ссылка доступна после перезапуска контейнера**

![Статистика ссылки после перезапуска](docs/screenshots/09-shorturl-after-restart.png)

</details>

## Локальный запуск

Из корня проекта создайте и активируйте виртуальное окружение, затем установите зависимости:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r todo_app\requirements.txt
```

Запустите каждый сервис в отдельном терминале:

```powershell
uvicorn main:app --app-dir todo_app --reload --port 8000
```

```powershell
uvicorn main:app --app-dir shorturl_app --reload --port 8001
```

Документация API: `http://localhost:8000/docs` и `http://localhost:8001/docs`.
Локальные SQLite-файлы создаются в `todo_app/data/todo.db` и `shorturl_app/data/shorturls.db`.

## Запуск в Docker

Docker-образы собираются из каталогов соответствующих сервисов. Создайте тома и запустите контейнеры:

```powershell
docker volume create todo_data
docker volume create shorturl_data
docker build -t todo-service:latest .\todo_app
docker build -t shorturl-service:latest .\shorturl_app
docker run -d --name todo-service -p 8000:80 -v todo_data:/app/data todo-service:latest
docker run -d --name shorturl-service -p 8001:80 -v shorturl_data:/app/data shorturl-service:latest
```

Чтобы проверить сохранность данных, пересоздайте контейнер, подключив тот же том. Не удаляйте именованный том, если хотите сохранить его базу.

## Публикация проекта

Docker-образы опубликованы в публичном Docker Hub:

- GitHub — [fastapi-microservices-final-homework](https://github.com/BeloeColeno/fastapi-microservices-final-homework)
- Docker Hub — [todo-service:latest](https://hub.docker.com/r/beloecoleno/todo-service)
- Docker Hub — [shorturl-service:latest](https://hub.docker.com/r/beloecoleno/shorturl-service)

Запуск опубликованных образов на другом компьютере:

```powershell
docker volume create todo_data
docker volume create shorturl_data
docker run -d -p 8000:80 -v todo_data:/app/data beloecoleno/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data beloecoleno/shorturl-service:latest
```

Ссылки на публичный GitHub-репозиторий и Docker Hub укажите в отчёте для LMS. Не добавляйте пароли или токены в репозиторий.
