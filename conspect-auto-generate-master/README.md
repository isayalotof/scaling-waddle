# 🎓 iSay - Генератор Профессиональных Конспектов Лекций

<div align="center">

![iSay](https://img.shields.io/badge/iSay-v2.0.0-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11+-green?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-teal?style=for-the-badge)
![React](https://img.shields.io/badge/React-18.2-blue?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?style=for-the-badge)

**Автоматическая генерация профессиональных конспектов из видео и аудио лекций**

[Возможности](#-возможности) • [Установка](#-быстрый-старт) • [Документация](#-документация) • [Технологии](#️-технологический-стек)

</div>

---

## 📖 Описание

**iSay** — это полнофункциональный веб-сервис для автоматической генерации профессиональных конспектов лекций в формате Markdown. Сервис автоматически транскрибирует видео и аудио файлы, извлекает код из транскрипции, и создаёт структурированные технические конспекты с помощью искусственного интеллекта Claude Sonnet 4.

### 🎯 Основные преимущества

- **Автоматическая транскрипция** — загружайте видео или аудио файлы, система сама извлечёт текст
- **Извлечение кода** — интеллектуальное распознавание и извлечение примеров кода из транскрипции
- **AI-генерация конспектов** — профессиональные конспекты на русском языке без лишней "воды"
- **Система авторизации** — защита доступа с помощью JWT токенов
- **Админ-панель** — управление пользователями и сертификатами доступа
- **Хранение файлов** — S3-совместимое хранилище через MinIO
- **Production-ready** — готов к развёртыванию в продакшене

---

## ✨ Возможности

### 🎬 Обработка медиа-файлов
- Загрузка видео файлов (MP4, AVI, MOV, MKV и другие)
- Загрузка аудио файлов (MP3, WAV, OGG, FLAC и другие)
- Автоматическое извлечение аудио из видео с помощью FFmpeg
- Конвертация аудио форматов в WAV для транскрипции

### 🗣️ Транскрипция речи
- Использование Vosk для распознавания русской речи
- Модель `vosk-model-small-ru-0.22` для быстрой и точной транскрипции
- Поддержка длинных аудио записей
- Автоматическое форматирование транскрипции

### 💻 Извлечение кода
- Автоматическое распознавание примеров кода в транскрипции
- Поддержка различных языков программирования
- Возможность добавления кода вручную
- Объединение автоматически извлечённого и вручную введённого кода

### 🤖 Генерация конспектов
- Использование Claude Sonnet 4 для создания конспектов
- Профессиональный академический стиль
- Техническая направленность без декоративных элементов
- Структурированная подача информации
- Конспекты на русском языке
- Опциональное указание темы для более точной генерации

### 👥 Система пользователей
- Регистрация с сертификатом доступа
- Авторизация через JWT токены
- Первый пользователь автоматически становится администратором
- Админ-панель для управления системой

### 🔐 Админ-панель
- Управление сертификатами доступа
- Создание новых сертификатов с опциональным сроком действия
- Управление пользователями (активация/деактивация)
- Просмотр статистики пользователей

### 📦 Хранение данных
- Хранение видео/аудио файлов в MinIO (S3-совместимое хранилище)
- PostgreSQL для метаданных и конспектов
- Redis для кэширования и сессий

---

## 🛠️ Технологический стек

### Backend
- **FastAPI** — современный асинхронный веб-фреймворк на Python
- **PostgreSQL 16** — реляционная база данных
- **Redis 7** — кэширование и управление сессиями
- **MinIO** — S3-совместимое объектное хранилище
- **Vosk** — библиотека для распознавания речи
- **FFmpeg** — обработка видео и аудио файлов
- **Anthropic Claude API** — генерация конспектов с помощью AI
- **JWT** — аутентификация и авторизация
- **uv** — быстрый менеджер пакетов Python
- **Pydantic** — валидация данных
- **bcrypt** — хеширование паролей

### Frontend
- **React 18** — библиотека для создания пользовательского интерфейса
- **Vite** — быстрый инструмент сборки
- **React Markdown** — рендеринг Markdown
- **CSS3** — современные стили с градиентами и анимациями

### Infrastructure
- **Docker & Docker Compose** — контейнеризация приложения
- **Nginx** — обратный прокси и балансировка нагрузки
- **Health Checks** — мониторинг состояния сервисов

---

## 📋 Требования

### Системные требования
- **Docker** версии 20.10 или выше
- **Docker Compose** версии 2.0 или выше
- **Минимум 4 GB RAM** (рекомендуется 8 GB)
- **Минимум 10 GB свободного места** на диске (для моделей Vosk и загруженных файлов)

### Необходимые ключи и настройки
- **Anthropic API Key** — получить можно на [console.anthropic.com](https://console.anthropic.com/settings/keys)
- **Vosk модель** — автоматически загружается при первом запуске (требуется интернет)

---

## 🚀 Быстрый старт

### Шаг 1: Клонирование репозитория

```bash
git clone <your-repo-url>
cd innoprog
```

### Шаг 2: Настройка переменных окружения

Создайте файл `.env` на основе шаблона:

```bash
cp env.template .env
```

Откройте `.env` и настройте следующие параметры:

```env
# Обязательные параметры
ANTHROPIC_API_KEY=your-api-key-here
ADMIN_ACCESS_CERTIFICATE=your-secure-admin-certificate

# Безопасность (обязательно измените в продакшене!)
DATABASE_PASSWORD=your-secure-database-password
REDIS_PASSWORD=your-secure-redis-password
JWT_SECRET_KEY=your-secure-jwt-secret-key
MINIO_ROOT_USER=your-minio-admin-user
MINIO_ROOT_PASSWORD=your-secure-minio-password
```

### Шаг 3: Загрузка модели Vosk

#### Автоматическая загрузка (рекомендуется)

Модель `vosk-model-small-ru-0.22` будет автоматически загружена при первом запуске бэкенда.

#### Ручная загрузка (опционально)

Для Linux/Mac:
```bash
mkdir -p backend/vosk-models
cd backend/vosk-models
wget https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip
unzip vosk-model-small-ru-0.22.zip
```

Для Windows (PowerShell):
```powershell
New-Item -ItemType Directory -Force -Path backend\vosk-models
cd backend\vosk-models
Invoke-WebRequest -Uri "https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip" -OutFile "vosk-model-small-ru-0.22.zip"
Expand-Archive -Path "vosk-model-small-ru-0.22.zip" -DestinationPath .
```

### Шаг 4: Запуск приложения

```bash
# Сборка и запуск всех сервисов
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Проверка статуса сервисов
docker-compose ps
```

### Шаг 5: Доступ к приложению

Откройте браузер и перейдите по адресу:

```
http://localhost
```

Приложение будет готово к работе после того, как все сервисы станут здоровыми (обычно 1-2 минуты для первого запуска).

---

## 📱 Использование

### Первый запуск и создание администратора

1. Перейдите на страницу регистрации
2. Введите данные для создания аккаунта:
   - Email
   - Username (от 3 символов)
   - Password (минимум 6 символов, максимум 72 байта)
   - **Access Certificate** — используйте значение из `ADMIN_ACCESS_CERTIFICATE` из `.env`
3. Нажмите "Create Account"
4. Первый зарегистрированный пользователь автоматически становится администратором
5. После регистрации вы автоматически войдёте в систему

### Загрузка и обработка видео/аудио

1. **Загрузка файла**:
   - Нажмите на область загрузки или перетащите файл
   - Поддерживаются форматы: MP4, AVI, MOV, MKV, MP3, WAV, OGG, FLAC и другие

2. **Указание метаданных** (опционально):
   - **Название** — название для вашего конспекта
   - **Тема** — тема лекции (поможет AI создать более точный конспект)
   - **Код вручную** — если нужно добавить код, который не был распознан автоматически

3. **Обработка**:
   - Файл загружается на сервер
   - Автоматически извлекается аудио (для видео)
   - Выполняется транскрипция через Vosk
   - Извлекается код из транскрипции
   - Генерируется конспект через Claude API
   - Статус обработки отображается в реальном времени

4. **Просмотр результата**:
   - После завершения обработки конспект появится в списке ваших видео
   - Нажмите на элемент списка, чтобы просмотреть полный конспект
   - Конспект можно скопировать или скачать

### Работа с админ-панелью

Администратор имеет доступ к панели управления:

1. **Управление сертификатами**:
   - Создание новых сертификатов доступа
   - Установка срока действия (опционально)
   - Добавление заметок к сертификатам
   - Удаление неиспользованных сертификатов
   - Копирование кода сертификата

2. **Управление пользователями**:
   - Просмотр списка всех пользователей
   - Активация/деактивация пользователей
   - Удаление пользователей (кроме администраторов)
   - Просмотр статистики регистраций

---

## ⚙️ Конфигурация

### Переменные окружения

Все настройки приложения управляются через переменные окружения в файле `.env`. Полный список параметров:

#### База данных PostgreSQL

```env
DATABASE_HOST=localhost          # Хост базы данных (по умолчанию: localhost)
DATABASE_PORT=5432              # Порт базы данных (по умолчанию: 5432)
DATABASE_NAME=isay              # Имя базы данных (по умолчанию: isay)
DATABASE_USER=isay_user         # Пользователь базы данных (по умолчанию: isay_user)
DATABASE_PASSWORD=secure_password_change_me  # Пароль (ОБЯЗАТЕЛЬНО ИЗМЕНИТЕ!)
```

#### Redis

```env
REDIS_HOST=localhost            # Хост Redis (по умолчанию: localhost)
REDIS_PORT=6379                # Порт Redis (по умолчанию: 6379)
REDIS_PASSWORD=redis_password_change_me  # Пароль Redis (ОБЯЗАТЕЛЬНО ИЗМЕНИТЕ!)
```

#### MinIO (S3-хранилище)

```env
MINIO_ENDPOINT=localhost:9000   # Endpoint MinIO (по умолчанию: localhost:9000)
MINIO_ACCESS_KEY=minioadmin     # Access Key (ОБЯЗАТЕЛЬНО ИЗМЕНИТЕ!)
MINIO_SECRET_KEY=minioadmin123  # Secret Key (ОБЯЗАТЕЛЬНО ИЗМЕНИТЕ!)
MINIO_BUCKET=isay-videos        # Имя bucket для хранения файлов
```

#### JWT Аутентификация

```env
JWT_SECRET_KEY=change_this_secret_key_in_production  # Секретный ключ (ОБЯЗАТЕЛЬНО ИЗМЕНИТЕ!)
JWT_ALGORITHM=HS256             # Алгоритм шифрования (по умолчанию: HS256)
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=10080  # Время жизни токена в минутах (по умолчанию: 10080 = 7 дней)
```

#### Сертификат администратора

```env
ADMIN_ACCESS_CERTIFICATE=CHANGE_THIS_ADMIN_CERTIFICATE_IN_PRODUCTION
# Сертификат для создания первого администратора
# Используется только один раз при первой регистрации
# После создания первого админа этот сертификат становится недействительным
```

#### Настройки приложения

```env
APP_HOST=0.0.0.0               # Хост для бэкенда (по умолчанию: 0.0.0.0)
APP_PORT=8000                  # Порт бэкенда (по умолчанию: 8000)
CORS_ORIGINS=http://localhost:3000  # Разрешённые CORS origins (разделяйте запятыми)
```

#### Загрузка файлов

```env
MAX_UPLOAD_SIZE=524288000      # Максимальный размер файла в байтах (по умолчанию: 500 MB)
```

#### Anthropic API

```env
ANTHROPIC_API_KEY=your-api-key-here  # API ключ Anthropic (ОБЯЗАТЕЛЬНО!)
# Получить можно на: https://console.anthropic.com/settings/keys

# Proxy для API (необязательно)
# Используйте, если API Claude недоступен в вашей стране
# Формат: http://proxy.example.com:8080
# Или с аутентификацией: http://username:password@proxy.example.com:8080
ANTHROPIC_PROXY=http://proxy.example.com:8080
```

---

## 🏗️ Архитектура проекта

### Структура директорий

```
innoprog/
├── backend/                    # Backend приложение (FastAPI)
│   ├── app/
│   │   ├── api/               # API эндпоинты
│   │   │   ├── admin.py       # Админ-панель API
│   │   │   ├── auth.py        # Аутентификация
│   │   │   ├── health.py      # Health checks
│   │   │   ├── notes.py       # Управление конспектами (legacy)
│   │   │   └── videos.py      # Загрузка и обработка видео/аудио
│   │   ├── models/            # Модели данных
│   │   │   ├── certificate.py # Сертификаты доступа
│   │   │   ├── note.py        # Конспекты (legacy)
│   │   │   ├── user.py        # Пользователи
│   │   │   └── video.py       # Видео/аудио записи
│   │   ├── schemas/           # Pydantic схемы
│   │   │   ├── admin.py       # Схемы для админ-панели
│   │   │   ├── auth.py        # Схемы аутентификации
│   │   │   ├── note.py        # Схемы конспектов
│   │   │   └── video.py       # Схемы видео
│   │   ├── services/          # Бизнес-логика
│   │   │   ├── auth_service.py          # Аутентификация
│   │   │   ├── code_extraction_service.py  # Извлечение кода
│   │   │   ├── llm_service.py           # Claude API интеграция
│   │   │   ├── note_service.py          # Управление конспектами
│   │   │   ├── storage_service.py       # MinIO интеграция
│   │   │   ├── transcription_service.py # Vosk транскрипция
│   │   │   └── video_service.py         # Обработка видео/аудио
│   │   ├── config.py          # Конфигурация приложения
│   │   ├── database.py        # Подключение к БД
│   │   ├── dependencies.py    # Dependency injection
│   │   └── main.py            # Точка входа FastAPI
│   ├── migrations/            # SQL миграции
│   │   ├── 001_initial_schema.sql
│   │   ├── 002_add_users_and_videos.sql
│   │   ├── 003_add_admin_and_certificates.sql
│   │   └── run_migrations.py
│   ├── vosk-models/           # Модели Vosk для распознавания речи
│   │   └── vosk-model-small-ru-0.22/
│   ├── Dockerfile
│   └── pyproject.toml         # Зависимости Python
│
├── frontend/                   # Frontend приложение (React)
│   ├── src/
│   │   ├── components/        # React компоненты
│   │   │   ├── AdminPanel.jsx      # Админ-панель
│   │   │   ├── AuthForms.css       # Стили форм авторизации
│   │   │   ├── Header.jsx          # Шапка сайта
│   │   │   ├── HistorySection.jsx  # История конспектов
│   │   │   ├── InputSection.jsx    # Ввод данных (legacy)
│   │   │   ├── LoginForm.jsx       # Форма входа
│   │   │   ├── OutputSection.jsx   # Вывод конспекта (legacy)
│   │   │   ├── RegisterForm.jsx    # Форма регистрации
│   │   │   └── VideoUpload.jsx     # Загрузка видео/аудио
│   │   ├── utils/
│   │   │   └── auth.js        # Утилиты аутентификации
│   │   ├── App.jsx            # Главный компонент
│   │   └── main.jsx           # Точка входа
│   ├── Dockerfile
│   ├── package.json
│   └── vite.config.js
│
├── nginx/                      # Конфигурация Nginx
│   └── nginx.conf
│
├── compose.yml                 # Docker Compose конфигурация
├── env.template                # Шаблон переменных окружения
└── README.md                   # Этот файл
```

### Архитектура Backend

Приложение построено по принципам **чистой архитектуры** и **Dependency Injection**:

1. **API Layer** (`app/api/`) — обработка HTTP запросов, валидация входных данных
2. **Service Layer** (`app/services/`) — бизнес-логика, взаимодействие с внешними сервисами
3. **Model Layer** (`app/models/`) — модели данных и репозитории для работы с БД
4. **Schema Layer** (`app/schemas/`) — Pydantic схемы для валидации и сериализации

### Архитектура Frontend

Frontend построен на **React** с использованием функциональных компонентов и хуков:

- **Компонентная архитектура** — переиспользуемые UI компоненты
- **Утилиты аутентификации** — централизованное управление токенами и сессиями
- **Состояние приложения** — управление через React hooks (useState, useEffect)
- **Стилизация** — CSS модули с градиентами и анимациями

### Поток обработки видео/аудио

1. **Загрузка файла** → сохранение во временное хранилище
2. **Валидация** → проверка типа и размера файла
3. **Определение типа** → видео или аудио файл
4. **Извлечение аудио** (для видео):
   - Использование FFmpeg для конвертации
   - Сохранение во временный WAV файл
5. **Транскрипция**:
   - Загрузка модели Vosk (singleton)
   - Обработка аудио блоками
   - Формирование полной транскрипции
6. **Извлечение кода**:
   - Анализ транскрипции на наличие кода
   - Распознавание различных языков программирования
   - Объединение с кодом, введённым вручную
7. **Генерация конспекта**:
   - Отправка транскрипции и кода в Claude API
   - Получение структурированного конспекта
8. **Сохранение**:
   - Загрузка исходного файла в MinIO
   - Сохранение метаданных и конспекта в PostgreSQL
9. **Уведомление** → обновление статуса в базе данных

---

## 🌐 API Документация

### Базовый URL

```
http://localhost/api
```

Все эндпоинты требуют заголовок `Authorization: Bearer <token>` кроме `/auth/login` и `/auth/register`.

### Аутентификация

#### POST `/api/auth/register`

Регистрация нового пользователя.

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "secure_password",
  "access_certificate": "certificate_code"
}
```

**Response (201):**
```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer"
}
```

#### POST `/api/auth/login`

Вход в систему.

**Request Body:**
```json
{
  "username": "username",
  "password": "secure_password"
}
```

**Response (200):**
```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer"
}
```

#### GET `/api/auth/me`

Получение информации о текущем пользователе.

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_admin": false,
  "created_at": "2025-01-01T00:00:00Z"
}
```

### Видео и аудио

#### POST `/api/videos/upload`

Загрузка видео или аудио файла для обработки.

**Content-Type:** `multipart/form-data`

**Form Data:**
- `file` (file, required) — видео или аудио файл
- `title` (string, optional) — название конспекта
- `topic` (string, optional) — тема лекции
- `manual_code` (string, optional) — код для добавления вручную

**Response (201):**
```json
{
  "id": 1,
  "title": "Название конспекта",
  "status": "processing",
  "created_at": "2025-01-01T00:00:00Z"
}
```

#### GET `/api/videos/`

Получение списка всех видео/аудио текущего пользователя.

**Response (200):**
```json
{
  "videos": [
    {
      "id": 1,
      "title": "Название",
      "status": "completed",
      "error_message": null,
      "generated_note": "# Конспект\n\n...",
      "created_at": "2025-01-01T00:00:00Z"
    }
  ]
}
```

#### GET `/api/videos/{video_id}`

Получение информации о конкретном видео/аудио.

**Response (200):**
```json
{
  "id": 1,
  "title": "Название",
  "status": "completed",
  "transcription": "Транскрипция...",
  "code": "Код...",
  "generated_note": "# Конспект\n\n...",
  "created_at": "2025-01-01T00:00:00Z"
}
```

### Админ-панель

Все эндпоинты админ-панели требуют прав администратора.

#### POST `/api/admin/certificates`

Создание нового сертификата доступа.

**Request Body:**
```json
{
  "expires_in_days": 30,  // Опционально: срок действия в днях
  "notes": "Для группы студентов"  // Опционально: заметки
}
```

**Response (201):**
```json
{
  "id": 1,
  "certificate_code": "ABC123XYZ789",
  "is_used": false,
  "expires_at": "2025-02-01T00:00:00Z",
  "created_at": "2025-01-01T00:00:00Z"
}
```

#### GET `/api/admin/certificates`

Получение списка всех сертификатов.

**Response (200):**
```json
{
  "certificates": [
    {
      "id": 1,
      "certificate_code": "ABC123XYZ789",
      "is_used": false,
      "used_by": null,
      "used_at": null,
      "expires_at": "2025-02-01T00:00:00Z",
      "created_at": "2025-01-01T00:00:00Z"
    }
  ]
}
```

#### DELETE `/api/admin/certificates/{certificate_id}`

Удаление сертификата (только неиспользованных).

**Response (204):** No Content

#### GET `/api/admin/users`

Получение списка всех пользователей.

**Response (200):**
```json
{
  "users": [
    {
      "id": 1,
      "email": "user@example.com",
      "username": "username",
      "is_admin": false,
      "is_active": true,
      "created_at": "2025-01-01T00:00:00Z"
    }
  ],
  "total": 1
}
```

#### PATCH `/api/admin/users/{user_id}`

Обновление пользователя (только `is_active`).

**Request Body:**
```json
{
  "is_active": false
}
```

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_admin": false,
  "is_active": false
}
```

#### DELETE `/api/admin/users/{user_id}`

Удаление пользователя (администраторы защищены от удаления).

**Response (204):** No Content

### Health Check

#### GET `/api/health`

Проверка состояния сервиса.

**Response (200):**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-01T00:00:00Z"
}
```

---

## 🗄️ База данных

### Схема базы данных

Приложение использует PostgreSQL для хранения данных. Все миграции находятся в директории `backend/migrations/`.

#### Таблица `users`

Хранение информации о пользователях.

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

#### Таблица `videos`

Хранение информации о загруженных видео/аудио файлах и конспектах.

```sql
CREATE TABLE videos (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255),
    s3_key VARCHAR(500) NOT NULL,
    status VARCHAR(50) DEFAULT 'processing',
    transcription TEXT,
    code TEXT,
    generated_note TEXT,
    error_message TEXT,
    duration INTEGER,  -- Длительность в секундах
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

#### Таблица `access_certificates`

Хранение сертификатов доступа для регистрации.

```sql
CREATE TABLE access_certificates (
    id SERIAL PRIMARY KEY,
    certificate_code VARCHAR(100) UNIQUE NOT NULL,
    is_used BOOLEAN DEFAULT FALSE,
    used_by INTEGER REFERENCES users(id),
    used_at TIMESTAMP WITH TIME ZONE,
    created_by INTEGER REFERENCES users(id),
    expires_at TIMESTAMP WITH TIME ZONE,
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

#### Таблица `notes` (legacy)

Старая таблица для конспектов (сохранена для обратной совместимости).

```sql
CREATE TABLE notes (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255),
    transcription TEXT NOT NULL,
    code TEXT NOT NULL,
    generated_note TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

### Миграции

Миграции выполняются автоматически при первом запуске через контейнер `migrations`. Порядок выполнения:

1. `001_initial_schema.sql` — создание базовых таблиц
2. `002_add_users_and_videos.sql` — добавление пользователей и видео
3. `003_add_admin_and_certificates.sql` — добавление админ-прав и сертификатов

Миграции идемпотентны и могут быть запущены несколько раз без ошибок.

---

## 🛠️ Разработка

### Запуск в режиме разработки

#### Backend

```bash
cd backend

# Установка uv (если не установлен)
pip install uv

# Установка зависимостей
uv pip install -e .

# Настройка переменных окружения (создайте .env)
export DATABASE_HOST=localhost
export DATABASE_PORT=5432
export DATABASE_NAME=isay
export DATABASE_USER=isay_user
export DATABASE_PASSWORD=your_password
export ANTHROPIC_API_KEY=your-api-key
# ... другие переменные

# Запуск сервера разработки
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
cd frontend

# Установка зависимостей
npm install

# Запуск dev-сервера
npm run dev
```

Приложение будет доступно на `http://localhost:5173` (Vite default port).

### Структура кода

#### Backend (Python)

- **Чистая архитектура** — разделение на слои (API, Services, Models)
- **Dependency Injection** — управление зависимостями через FastAPI
- **Pydantic** — валидация данных и схемы
- **Pure SQL** — использование psycopg2 без ORM
- **Type hints** — полная поддержка типизации

#### Frontend (React)

- **Функциональные компоненты** — использование React Hooks
- **Компонентный подход** — переиспользуемые UI компоненты
- **Централизованные утилиты** — управление аутентификацией
- **CSS модули** — изолированные стили компонентов

### Тестирование

```bash
# Backend тесты (если есть)
cd backend
pytest

# Frontend тесты (если есть)
cd frontend
npm test
```

### Добавление новых функций

1. **Добавление нового API эндпоинта**:
   - Создайте или обновите файл в `backend/app/api/`
   - Добавьте схемы в `backend/app/schemas/`
   - Реализуйте бизнес-логику в `backend/app/services/`

2. **Добавление новой модели данных**:
   - Создайте файл в `backend/app/models/`
   - Создайте миграцию SQL в `backend/migrations/`
   - Обновите схемы в `backend/app/schemas/`

3. **Добавление нового UI компонента**:
   - Создайте компонент в `frontend/src/components/`
   - Добавьте стили (если необходимо)
   - Интегрируйте в `frontend/src/App.jsx`

---

## 🐳 Docker команды

### Основные команды

```bash
# Запуск всех сервисов в фоновом режиме
docker-compose up -d

# Запуск с пересборкой образов
docker-compose up -d --build

# Остановка всех сервисов
docker-compose down

# Остановка с удалением volumes (ОСТОРОЖНО: удалит данные!)
docker-compose down -v

# Просмотр логов всех сервисов
docker-compose logs -f

# Просмотр логов конкретного сервиса
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db

# Проверка статуса сервисов
docker-compose ps

# Выполнение команд в контейнере
docker-compose exec backend bash
docker-compose exec db psql -U isay_user -d isay

# Перезапуск конкретного сервиса
docker-compose restart backend
docker-compose restart frontend
```

### Работа с базой данных

```bash
# Подключение к PostgreSQL
docker-compose exec db psql -U isay_user -d isay

# Создание бэкапа базы данных
docker-compose exec db pg_dump -U isay_user isay > backup.sql

# Восстановление из бэкапа
docker-compose exec -T db psql -U isay_user isay < backup.sql
```

### Работа с MinIO

MinIO доступен через веб-интерфейс:
- **Endpoint:** http://localhost:9000
- **Console:** http://localhost:9001
- **Credentials:** из `.env` (MINIO_ROOT_USER / MINIO_ROOT_PASSWORD)

### Очистка

```bash
# Остановка и удаление контейнеров
docker-compose down

# Удаление образов
docker-compose down --rmi all

# Полная очистка (контейнеры + volumes + образы)
docker-compose down -v --rmi all

# Очистка неиспользуемых ресурсов Docker
docker system prune -a
```

---

## 🔒 Безопасность

### Рекомендации по безопасности

#### Обязательные настройки для продакшена

1. **Изменение всех паролей и ключей**:
   - `DATABASE_PASSWORD` — используйте сложный пароль
   - `REDIS_PASSWORD` — используйте сложный пароль
   - `JWT_SECRET_KEY` — используйте криптографически стойкий ключ
   - `MINIO_ROOT_USER` и `MINIO_ROOT_PASSWORD` — измените дефолтные значения
   - `ADMIN_ACCESS_CERTIFICATE` — используйте уникальный сертификат

2. **Настройка CORS**:
   ```env
   CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
   ```

3. **Использование HTTPS**:
   - Настройте SSL сертификат для Nginx
   - Используйте Let's Encrypt для бесплатного сертификата

4. **Ограничение размера загрузки**:
   - Настройте `MAX_UPLOAD_SIZE` в зависимости от ваших потребностей
   - Настройте `client_max_body_size` в Nginx

5. **Регулярные обновления**:
   - Обновляйте Docker образы
   - Следите за обновлениями зависимостей

### Защита от уязвимостей

- ✅ **SQL Injection** — все запросы используют параметризованные запросы
- ✅ **XSS** — React автоматически экранирует пользовательский ввод
- ✅ **CSRF** — используется JWT токен в заголовках
- ✅ **Password Hashing** — используется bcrypt с солью
- ✅ **Rate Limiting** — может быть добавлен через middleware
- ✅ **Input Validation** — Pydantic схемы валидируют все входные данные

### Мониторинг и логирование

Приложение логирует важные события:
- Успешные и неудачные попытки входа
- Ошибки обработки файлов
- Статусы обработки видео/аудио

Логи можно просматривать через:
```bash
docker-compose logs -f backend
```

---

## 🔧 Устранение неполадок

### Проблемы при запуске

#### Сервис не запускается

```bash
# Проверьте статус всех сервисов
docker-compose ps

# Просмотрите логи проблемного сервиса
docker-compose logs -f [service_name]

# Проверьте, не заняты ли порты
netstat -tuln | grep :80  # Nginx
netstat -tuln | grep :5432  # PostgreSQL
netstat -tuln | grep :6379  # Redis
netstat -tuln | grep :9000  # MinIO
```

#### Backend не подключается к базе данных

1. Убедитесь, что контейнер БД запущен:
   ```bash
   docker-compose ps db
   ```

2. Проверьте переменные окружения:
   ```bash
   docker-compose exec backend env | grep DATABASE
   ```

3. Проверьте логи миграций:
   ```bash
   docker-compose logs migrations
   ```

#### Модель Vosk не загружается

1. Убедитесь, что модель загружена:
   ```bash
   ls -la backend/vosk-models/vosk-model-small-ru-0.22/
   ```

2. Проверьте путь в логах бэкенда:
   ```bash
   docker-compose logs backend | grep vosk
   ```

3. Перезагрузите модель (перезапустите бэкенд):
   ```bash
   docker-compose restart backend
   ```

### Проблемы с обработкой файлов

#### Ошибка 413 Request Entity Too Large

Увеличьте размер загрузки в Nginx:
```nginx
# В файле nginx/nginx.conf
client_max_body_size 200M;
```

#### Ошибка транскрипции

1. Проверьте формат файла (должен быть WAV для аудио или видео с аудио дорожкой)
2. Проверьте длительность файла (слишком длинные файлы могут вызывать проблемы)
3. Проверьте качество аудио (слишком тихий или искажённый звук)

#### Ошибка генерации конспекта

1. Проверьте, что API ключ Anthropic действителен:
   ```bash
   docker-compose exec backend env | grep ANTHROPIC_API_KEY
   ```

2. Проверьте логи бэкенда на ошибки API:
   ```bash
   docker-compose logs backend | grep -i anthropic
   ```

3. Убедитесь, что у вас есть кредиты на аккаунте Anthropic

4. **Если API Claude недоступен в вашей стране:**
   
   Настройте прокси-сервер в `.env` файле:
   ```env
   ANTHROPIC_PROXY=http://proxy.example.com:8080
   ```
   
   Или с аутентификацией:
   ```env
   ANTHROPIC_PROXY=http://username:password@proxy.example.com:8080
   ```
   
   После изменения перезапустите бэкенд:
   ```bash
   docker-compose restart backend
   ```
   
   **Где получить прокси?**
   - Используйте VPN-сервисы с поддержкой HTTP/HTTPS прокси
   - Разместите собственный прокси-сервер в стране с доступом к Claude API
   - Используйте прокси-провайдеров (например, Bright Data, Oxylabs)

### Проблемы с аутентификацией

#### Не могу войти после регистрации

1. Проверьте, что токен сохраняется в браузере (Developer Tools → Application → Local Storage)
2. Проверьте логи бэкенда на ошибки аутентификации
3. Убедитесь, что JWT_SECRET_KEY одинаковый при каждом запуске

#### Ошибка "password cannot be longer than 72 bytes"

Пароль автоматически обрезается до 72 байт при хешировании. Используйте пароль не длиннее 50-60 символов для безопасности.

### Проблемы с админ-панелью

#### Нет доступа к админ-панели

1. Убедитесь, что вы первый зарегистрированный пользователь (автоматически становится админом)
2. Проверьте поле `is_admin` в базе данных:
   ```sql
   SELECT id, email, username, is_admin FROM users;
   ```

#### Не могу создать сертификат

1. Убедитесь, что вы вошли как администратор
2. Проверьте логи бэкенда на ошибки

### Производительность

#### Медленная обработка видео

- Увеличьте ресурсы Docker (CPU и RAM)
- Используйте более быструю модель Vosk (но менее точную)
- Обрабатывайте более короткие сегменты

#### Высокое использование памяти

- Модель Vosk загружается в память при старте (около 400 MB)
- Каждый запрос к Claude API может быть ресурсозатратным
- Рекомендуется минимум 4 GB RAM, желательно 8 GB

---

## ❓ Часто задаваемые вопросы (FAQ)

### Как изменить модель Vosk?

1. Загрузите новую модель в `backend/vosk-models/`
2. Обновите путь в `backend/app/services/transcription_service.py`
3. Пересоберите контейнер бэкенда:
   ```bash
   docker-compose build backend
   docker-compose up -d backend
   ```

### Можно ли использовать другие языки кроме русского?

Да, загрузите соответствующую модель Vosk и обновите код. В настоящее время система настроена для русского языка.

### Как увеличить лимит токенов для генерации конспекта?

Измените `_max_tokens` в `backend/app/services/llm_service.py` (по умолчанию 10000).

### Как настроить автоматическое удаление старых файлов?

Добавьте cron job или scheduled task для очистки старых записей в базе данных и файлов в MinIO.

### Можно ли использовать внешнюю базу данных?

Да, измените `DATABASE_HOST` в `.env` на внешний хост и убедитесь, что база данных доступна.

### Как использовать прокси для API Claude?

Если API Claude недоступен в вашей стране, добавьте в `.env`:

```env
ANTHROPIC_PROXY=http://proxy.example.com:8080
```

Для прокси с аутентификацией:

```env
ANTHROPIC_PROXY=http://username:password@proxy.example.com:8080
```

После добавления перезапустите бэкенд:
```bash
docker-compose restart backend
```

### Как сделать резервную копию данных?

```bash
# База данных
docker-compose exec db pg_dump -U isay_user isay > backup_$(date +%Y%m%d).sql

# MinIO данные
# Используйте MinIO Client (mc) для синхронизации bucket
```

### Как добавить больше администраторов?

Администратор может создавать сертификаты и регистрировать новых пользователей. Первый пользователь автоматически становится админом при использовании `ADMIN_ACCESS_CERTIFICATE`.

### Поддерживаются ли другие форматы видео/аудио?

Система поддерживает все форматы, которые может обработать FFmpeg. Список форматов можно расширить в `backend/app/config.py`.

---

## 📚 Дополнительная документация

### Полезные ссылки

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [Vosk Documentation](https://alphacephei.com/vosk/)
- [Anthropic Claude API](https://docs.anthropic.com/)
- [MinIO Documentation](https://min.io/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)

### Внутренние ресурсы

- Конфигурация: `backend/app/config.py`
- Миграции БД: `backend/migrations/`
- API эндпоинты: `backend/app/api/`
- React компоненты: `frontend/src/components/`

---

## 🤝 Вклад в проект

Мы приветствуем вклад в развитие проекта! Пожалуйста:

1. Создайте fork репозитория
2. Создайте ветку для новой функции (`git checkout -b feature/amazing-feature`)
3. Внесите изменения и добавьте тесты
4. Убедитесь, что все тесты проходят
5. Создайте commit с описательным сообщением
6. Отправьте изменения (`git push origin feature/amazing-feature`)
7. Создайте Pull Request

### Руководство по стилю кода

- **Python:** следуйте PEP 8, используйте type hints
- **JavaScript/React:** следуйте ESLint правилам, используйте функциональные компоненты
- **SQL:** используйте UPPERCASE для ключевых слов, форматируйте для читаемости
- **Коммиты:** используйте понятные сообщения на английском или русском

---



## 🙏 Благодарности

- [Anthropic](https://www.anthropic.com/) за Claude AI
- [FastAPI](https://fastapi.tiangolo.com/) за отличный веб-фреймворк
- [React](https://react.dev/) за библиотеку UI
- [Vosk](https://alphacephei.com/vosk/) за распознавание речи
- [MinIO](https://min.io/) за S3-совместимое хранилище

---

## 📞 Поддержка

Если у вас возникли вопросы или проблемы:

1. Проверьте раздел [Устранение неполадок](#-устранение-неполадок)
2. Изучите [FAQ](#-часто-задаваемые-вопросы-faq)
3. Создайте issue в репозитории GitHub
4. Проверьте существующие issues на похожие проблемы

---

## 📊 Статистика проекта

- **Версия:** 2.0.0
- **Языки:** Python, JavaScript, SQL
- **Фреймворки:** FastAPI, React
- **База данных:** PostgreSQL 16
- **Хранилище:** MinIO (S3-совместимое)
- **Контейнеризация:** Docker & Docker Compose

---

<div align="center">

**Создано с ❤️ используя FastAPI, React и Claude AI**

⭐ Если проект был полезен, поставьте звезду!

</div>

---
