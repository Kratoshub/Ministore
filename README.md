# MiniStore (Django)

Small ecommerce demo built with Django + SQLite.

## Run locally (Windows)

```powershell
# from the repo root
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python ecommerce_demo\manage.py migrate
python ecommerce_demo\manage.py seed_products --count 120 --clear
python ecommerce_demo\manage.py runserver
```

Open: http://127.0.0.1:8000/

## Deploy on Render (recommended)

GitHub Pages cannot run Django (it only hosts static files). Use Render to run Django as a web service.

1) Go to Render → **New** → **Web Service** → connect your GitHub repo.

2) Settings (suggested):
- **Build Command**: `pip install -r requirements.txt; cd ecommerce_demo; python manage.py collectstatic --noinput; python manage.py migrate`
- **Start Command**: `cd ecommerce_demo; gunicorn ecommerce_demo.wsgi:application`

3) Environment variables:
- `DEBUG` = `0`
- `SECRET_KEY` = (generate a random long string)
- `ALLOWED_HOSTS` = `ministore.onrender.com` (or your Render domain)
- Optional: `SECURE_SSL_REDIRECT` = `1`
- Optional: `CSRF_TRUSTED_ORIGINS` = `https://ministore.onrender.com`

4) Database:
- For a real deployment, create a Render Postgres database and set `DATABASE_URL` on the service.
- If you skip Postgres, Render's filesystem is ephemeral; SQLite data may reset on redeploy.

After deploy:
- Create admin user: `cd ecommerce_demo; python manage.py createsuperuser`
- (Optional) seed demo products: `cd ecommerce_demo; python manage.py seed_products --count 120`

## Admin

```powershell
python ecommerce_demo\manage.py createsuperuser
```

Then: http://127.0.0.1:8000/admin/

## Notes
- The included virtualenv folder `Renz/` is ignored by git.
- The SQLite DB is ignored by default (use migrations + seed command).
