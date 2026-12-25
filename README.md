ython -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env         
psql -U postgres -c "CREATE DATABASE farmers_market;"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

Screenshorts:
<img width="941" height="721" alt="4_products" src="https://github.com/user-attachments/assets/f33e8fc4-46e5-4d1a-9662-30892ffda322" />
<img width="457" height="453" alt="3_signup_verification" src="https://github.com/user-attachments/assets/765925c0-ef85-4ccf-8cd4-0959b7e8c2eb" />
<img width="477" height="452" alt="2_signup" src="https://github.com/user-attachments/assets/5db6bfbe-e2e1-4fa2-a436-ac8788a37607" />
<img width="598" height="912" alt="1_home" src="https://github.com/user-attachments/assets/5416bf6b-0d1a-4261-b913-7b8e1c7c7bc2" />
<img width="692" height="910" alt="10_manager_dashboard" src="https://github.com/user-attachments/assets/7b8e21b2-2b83-46d2-87a2-d2b2c56ee1a2" />
<img width="942" height="732" alt="9_seller_dashboard" src="https://github.com/user-attachments/assets/dfb244d5-fb72-439c-b47c-92fe59eeee7f" />
<img width="951" height="735" alt="8_farmer_add_product" src="https://github.com/user-attachments/assets/d2f7d6f9-0093-4867-905c-39402e709260" />
<img width="952" height="705" alt="7_farmer_dashboard" src="https://github.com/user-attachments/assets/3c958892-0b59-4445-9b56-11ab330982a2" />
<img width="952" height="726" alt="6_checkout" src="https://github.com/user-attachments/assets/88272892-3bd5-4223-bd16-0ef0561e2362" />
