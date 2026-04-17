# BlogPlatform — Django Blog with Categories & Comments

A professional, full-featured blog platform built with **Django 6**, **MySQL**, **Bootstrap 5**, and **Django REST Framework**.

---

## Features

| Feature | Details |
|---|---|
| User Auth | Registration, Login/Logout, Profile with avatar |
| Articles | Create/Edit/Delete with CKEditor WYSIWYG, cover images, excerpt |
| Categories | CRUD, category pages, article counts |
| Tags | Many-to-many via django-taggit, filter by tag |
| Comments | Threaded (replies), approval moderation, author email notification |
| Search | Full-text search across title, content, tags |
| Likes | Toggle like with live AJAX counter |
| Bookmarks | Save/unsave articles, visible on profile |
| REST API | JWT-authenticated DRF endpoints for articles & categories |
| Admin | Enhanced Django admin with inline profiles |
| Pagination | 6 articles per page, configurable via `ARTICLES_PER_PAGE` |
| Social Share | Twitter/X, Facebook, LinkedIn, copy-link buttons |

---

## Tech Stack

- **Backend**: Django 6.0, Python 3.12
- **Database**: MySQL 8+ (via mysqlclient)
- **Frontend**: Bootstrap 5.3, Bootstrap Icons, Google Fonts (Inter + Playfair Display)
- **Rich Text**: django-ckeditor with image upload
- **Tags**: django-taggit
- **API**: Django REST Framework + SimpleJWT
- **Environment**: django-environ

---

## Project Structure

```
blog_platform/          # Django project settings & URLs
apps/
  users/                # Registration, login, profiles
  articles/             # Article CRUD, likes, bookmarks
  categories/           # Category management
  comments/             # Comment & reply system
  api/                  # REST API (DRF)
templates/
  base.html             # Base layout
  partials/             # Navbar, footer, cards, pagination
  articles/             # Article templates
  categories/           # Category templates
  users/                # Auth & profile templates
static/
  css/main.css          # Custom styles
  js/main.js            # Interactivity
media/                  # User-uploaded files (avatars, images)
```

---

## Installation Guide

### 1. Prerequisites

- Python 3.10+
- MySQL 8.0+
- pip

### 2. Clone & Set Up Virtual Environment

```bash
git clone <your-repo-url>
cd blog_platform

python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

> **Windows note**: If `mysqlclient` fails, install the [MySQL Connector C](https://dev.mysql.com/downloads/connector/c/) first,
> or use `pip install mysqlclient --only-binary :all:`.

### 4. Create MySQL Database

```sql
CREATE DATABASE blog_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'blog_user'@'localhost' IDENTIFIED BY 'yourpassword';
GRANT ALL PRIVILEGES ON blog_platform.* TO 'blog_user'@'localhost';
FLUSH PRIVILEGES;
```

### 5. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```
SECRET_KEY=your-long-random-secret-key
DEBUG=True
DB_NAME=blog_platform
DB_USER=blog_user
DB_PASSWORD=yourpassword
EMAIL_HOST_USER=your@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### 6. Run Migrations

```bash
python manage.py migrate
```

### 7. Create Superuser

```bash
python manage.py createsuperuser
```

### 8. Collect Static Files (production)

```bash
python manage.py collectstatic
```

### 9. Start Development Server

```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## API Endpoints

Base URL: `/api/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/articles/` | List published articles |
| GET | `/api/articles/{slug}/` | Article detail |
| POST | `/api/articles/` | Create article (auth required) |
| PUT/PATCH | `/api/articles/{slug}/` | Update article (author only) |
| DELETE | `/api/articles/{slug}/` | Delete article (author only) |
| POST | `/api/articles/{slug}/like/` | Toggle like |
| POST | `/api/articles/{slug}/bookmark/` | Toggle bookmark |
| GET | `/api/categories/` | List categories |
| GET | `/api/categories/{slug}/` | Category detail |
| POST | `/api/auth/token/` | Obtain JWT token |
| POST | `/api/auth/token/refresh/` | Refresh JWT token |

### Authenticate with JWT

```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
  -d '{"username":"admin","password":"yourpassword"}' \
  -H "Content-Type: application/json"
```

Use the returned `access` token as `Authorization: Bearer <token>` header.

---

## Email Notifications

Set `EMAIL_BACKEND` to `django.core.mail.backends.smtp.EmailBackend` in `.env`
and fill in `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` (use a Gmail App Password).

During development the default `console` backend prints emails to the terminal.

---

## Admin Dashboard

Visit `/admin/` after creating a superuser. Provides:
- Full article, category, comment management
- Inline user profile editing
- List filtering, search, bulk actions

---

## License

MIT
