# TeamUp · Доска студенческих проектов

Студенты публикуют идеи и находят команду по роли или технологии. Первая версия рассчитана на одну открытую роль в каждом проекте.

## Лабораторная №1 · Интерфейс

Нужны Node.js 24 и pnpm 11. Из корня репозитория выполните

```sh
cd frontend
pnpm install --frozen-lockfile
pnpm dev
```

Откройте http://localhost:5173. Для проверки типов и сборки выполните `pnpm build`.

React Router переключает страницы. Radix Themes отвечает за формы и кнопки. В src/main.tsx находятся маршруты и локальное состояние, в pages.tsx — экраны, в data.ts — тип проекта и стартовые примеры. Данные этого макета остаются в localStorage текущего браузера. Чтобы начать заново, удалите ключи teamup.projects и teamup.sent.

| Экран | Что проверить |
|---|---|
| [Доска](docs/screenshots/board.png) · / | Наберите Campus или выберите тег. Откройте найденную карточку. |
| [Проект](docs/screenshots/project.png) · /projects/:id | Прочитайте описание и подайте заявку. [Подтверждение](docs/screenshots/sent.png) заменит кнопку и исключит повторную отправку. |
| [Мои заявки](docs/screenshots/applications.png) · /applications | Проверьте список отправленных заявок и перейдите к проекту. |
| [Новый проект](docs/screenshots/new.png) · /new | Заполните форму и опубликуйте идею. После обновления страницы карточка останется первой. |
| [Неизвестный адрес](docs/screenshots/missing.png) | Вернитесь на доску по ссылке. |

[Мобильный вид доски](docs/screenshots/mobile.png). На узких экранах карточки выстраиваются в одну колонку.

## Лабораторная №2 · API и PostgreSQL

Сервер работает отдельно от демонстрационного интерфейса. Проверяйте запросы в Swagger UI. Авторизации пока нет, логин заявителя передаётся явно. Запускайте локально.

### Подготовка

Проверено на Python 3.14 и PostgreSQL 18. Нужен Python не ниже 3.12. Запустите PostgreSQL. В psql от администратора выполните один раз

```sql
CREATE ROLE teamup LOGIN;
\password teamup
CREATE DATABASE teamup OWNER teamup;
```

Команда \password запросит новый пароль. Из корня проекта в PowerShell выполните

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

В backend/.env замените CHANGE_ME своим паролем. Специальные символы в пароле закодируйте для URL. Если сервер использует другой порт, поправьте и его. Файл .env исключён из Git.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

При старте SQLAlchemy создаёт недостающие таблицы в указанной базе. Существующие таблицы create_all не перестраивает. Откройте http://127.0.0.1:8000/docs и нажмите Try it out у нужного метода.

### Данные и сценарий проверки

В projects хранятся id (первичный ключ), название title, описание description, открытая роль role и массив tags из 1–6 тегов. Создайте проект через POST /api/projects

```json
{"title":"Campus Map","description":"Карта аудиторий","role":"Дизайнер","tags":["Figma","UX"]}
```

Скопируйте id из ответа вместо 1 в запросе POST /api/applications

```json
{"project_id":1,"applicant":"anna"}
```

В applications поле id служит первичным ключом, project_id ссылается на projects.id. Один проект принимает много заявок. Пара project_id и applicant уникальна, регистр логина не учитывается. Новая заявка получает статус pending. Для принятия отправьте {"status":"accepted"} через PATCH, для отказа используйте rejected. При удалении проекта PostgreSQL удаляет его заявки по ON DELETE CASCADE.

| Путь | Методы |
|---|---|
| /api/projects | POST, GET с необязательным фильтром ?tag=Figma |
| /api/projects/{id} | GET, PUT для полной замены полей, DELETE |
| /api/applications | POST, GET с необязательным фильтром ?project_id=1 |
| /api/applications/{id} | GET, PATCH для смены статуса, DELETE |

Создание возвращает 201, удаление 204. Ошибки 404 означают отсутствие записи, 409 — повторную заявку, 422 — ошибку входных данных. Поле detail описывает причину.

### Автоматическая проверка

Создайте отдельную базу командой `CREATE DATABASE teamup_test OWNER teamup;` в psql от администратора. В новом окне PowerShell из backend выполните

```powershell
$env:DATABASE_URL = ((Get-Content .env -Raw).Trim() -replace '^DATABASE_URL=', '') -replace '/teamup$', '/teamup_test'
.\.venv\Scripts\python.exe -m unittest -v
Remove-Item Env:DATABASE_URL
```

Тест создаёт временный проект, проверяет оба набора операций, фильтры, повторы, неверные значения и каскадное удаление. Для проверки сохранения он читает записи через отдельную сессию SQLAlchemy.

В app/config.py загружаются настройки, database.py открывает сессии, models.py описывает таблицы, schemas.py проверяет данные. Обработчики в routes.py вызывают операции из service.py. Точка входа — app/main.py.
