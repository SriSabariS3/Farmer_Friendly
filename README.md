ython -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env         
psql -U postgres -c "CREATE DATABASE farmers_market;"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
