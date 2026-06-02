# 🧠 Memory Card Game — Django + PostgreSQL

A full-stack, mobile-responsive Memory Card Game. Users register, log in, play
on three difficulty levels, earn scores based on speed/moves/accuracy, and
compete on a global leaderboard. Built with Django, PostgreSQL, and Bootstrap 5,
and ready to deploy on Render, Railway, or Heroku.

---

## ✨ Features

- **Authentication** — register (full name, username, email, phone, password +
  confirm), login, logout, password hashing, session management, CSRF
  protection (all via Django's auth system).
- **The game** — 4×4 / 6×6 / 8×8 grids, animated card flips, timer, move
  counter, match tracking, and a win modal.
- **Scoring** — computed **server-side** (the browser never sets the final
  score) from base points, accuracy, move penalty, and time penalty.
- **Leaderboard** — top scores plus fastest completion times, updated after
  every completed game.
- **Profile** — per-user stats and recent game history.
- **Admin dashboard** — Django admin to view users, edit/block (toggle
  `is_active`), delete, and inspect every game result.
- **Dark mode**, responsive layout, and clean transitions.

---

## 🗂️ Project structure

```
memory_card_game/
├── memory_card_game/      # settings, urls, wsgi/asgi
├── users/                 # custom user model (user_profiles table), auth views/forms/admin
├── game_app/              # game + leaderboard views, GameResult model, scoring, seed command
├── templates/             # base, home, users/, game/
├── static/                # css/, js/, images/
├── media/
├── requirements.txt
├── Procfile               # release: migrate · web: gunicorn
├── runtime.txt
├── .env.example
├── schema.sql             # PostgreSQL schema reference (migrate builds it for you)
├── manage.py
└── README.md
```

> **Note on the user table:** the spec asked for a `user_profiles` table holding
> the auth fields plus game stats. This project uses a **custom Django user
> model** (`users.UserProfile`, mapped to `db_table = "user_profiles"`) that
> extends `AbstractUser`. That keeps Django's secure password hashing, sessions,
> and admin while adding `full_name`, `phone_number`, `highest_score`,
> `total_games_played`, `wins`, and `created_at`.

---

## 🚀 Local setup

### 1. Create a virtual environment & install

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# edit .env with your SECRET_KEY and PostgreSQL credentials
```

### 3. Create the PostgreSQL database

```sql
CREATE DATABASE memory_game_db;
```

(Or, to try it instantly without PostgreSQL, set `USE_SQLITE=True` in `.env`.)

### 4. Migrate, seed, run

```bash
python manage.py migrate
python manage.py seed_users      # creates sample + admin users (see below)
python manage.py runserver
```

Open http://127.0.0.1:8000

---

## 👥 Sample test users

`python manage.py seed_users` creates:

| Username | Password        | Role         | Notes                          |
|----------|-----------------|--------------|--------------------------------|
| `rahim`  | `TestPass123!`  | Player       | Rahim Ahmed, +8801712345678    |
| `karim`  | `TestPass123!`  | Player       | Karim Hasan, +8801812345678    |
| `admin`  | `AdminPass123!` | Superuser    | Access `/admin/`               |

> Change these before any real deployment.

---

## 🔌 Environment variables

| Variable | Purpose |
|----------|---------|
| `SECRET_KEY` | Django secret key (set a long random value in production) |
| `DEBUG` | `True` locally, `False` in production |
| `ALLOWED_HOSTS` | Comma-separated hostnames |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated https origins |
| `DB_NAME` `DB_USER` `DB_PASSWORD` `DB_HOST` `DB_PORT` | PostgreSQL connection |
| `DATABASE_URL` | Used by Render/Railway/Heroku; overrides the `DB_*` vars |
| `USE_SQLITE` | `True` to use SQLite for quick local testing |
| `SECURE_SSL_REDIRECT` | Force HTTPS in production |

---

## ☁️ Deployment

The project ships with `Procfile`, `runtime.txt`, Gunicorn, and WhiteNoise
(compressed, hashed static files), so it's ready for the major Python hosts.

### Common steps (all platforms)
1. Push the repo to GitHub.
2. Create a managed PostgreSQL database on your host.
3. Set env vars: `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS=<your-domain>`,
   and either `DATABASE_URL` or the `DB_*` set. Add `DB_SSL_REQUIRE=True` if your
   provider requires SSL.
4. Static files are handled automatically by WhiteNoise. Run
   `python manage.py collectstatic --noinput` in the build step.
5. The `release` line in the `Procfile` runs migrations on each deploy.

### Render
- New **Web Service** → connect repo.
- Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Start: `gunicorn memory_card_game.wsgi`
- Add a Render PostgreSQL instance; Render injects `DATABASE_URL` and
  `RENDER_EXTERNAL_HOSTNAME` (the latter is auto-trusted in settings).

### Railway
- New project → deploy from GitHub → add a PostgreSQL plugin.
- Railway provides `DATABASE_URL`. Set `SECRET_KEY`, `DEBUG=False`,
  `ALLOWED_HOSTS`.
- Start command: `gunicorn memory_card_game.wsgi`.

### Heroku
```bash
heroku create
heroku addons:create heroku-postgresql:mini
heroku config:set SECRET_KEY=... DEBUG=False ALLOWED_HOSTS=<app>.herokuapp.com
git push heroku main
heroku run python manage.py seed_users
```
The `Procfile` handles `release` (migrate) and `web` (gunicorn).

---

## 🔐 Security

CSRF protection, Django password hashing (PBKDF2), ORM-based queries (SQL
injection safe), form validation, and — when `DEBUG=False` — HTTPS redirect,
secure/HSTS cookies, content-type nosniff, and clickjacking protection.

---

## 🎯 Scoring formula

```
score = base + accuracy_bonus − move_penalty − time_penalty
  base           : 1000 / 2500 / 5000  (easy / medium / hard)
  accuracy_bonus : up to 50% of base, scaled by (min_moves / actual_moves)
  move_penalty   : 15 points per extra move
  time_penalty   : 5 points per second
  (minimum score: 10)
```
