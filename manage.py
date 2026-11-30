# 1. Create and activate your virtual environment (macOS syntax)
python3.12 -m venv venv
source venv/bin/activate

# 2. Run manage.py commands
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
