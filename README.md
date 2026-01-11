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

## Admin

```powershell
python ecommerce_demo\manage.py createsuperuser
```

Then: http://127.0.0.1:8000/admin/

## Notes
- The included virtualenv folder `Renz/` is ignored by git.
- The SQLite DB is ignored by default (use migrations + seed command).
