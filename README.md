# Petal & Paw — Setup

1. Is `accounts` folder ko apne Django project ke andar rakho (jahan `manage.py` hai).
2. `settings.py` ke INSTALLED_APPS mein add karo:
   INSTALLED_APPS = [
       ...
       'accounts',
   ]
3. Project ki main `urls.py` mein:
   from django.urls import path, include
   urlpatterns = [
       path("", include("accounts.urls")),
   ]
4. Terminal:
   python manage.py makemigrations accounts
   python manage.py migrate
   python manage.py runserver
5. Browser mein kholo: http://127.0.0.1:8000/

Admin login: admin@demo.com / admin123
(ADMIN_EMAIL aur ADMIN_PASS accounts/views.py ke top pe hain, change kar sakti ho.)

Hash mode admin portal ke andar ek button se toggle hota hai (session-based).
OFF hone par naye accounts ka password seedha plain save hota hai -> admin portal
ki table mein wahi dikhega. ON karne par Django ka make_password() hash banata hai
aur check_password() login pe verify karta hai.
