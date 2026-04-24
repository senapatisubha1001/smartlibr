# SmartLib - Premium Library Management System

A modern, "Vibrant Glass & Mesh" themed library management system built with Django.

## Features
- **Premium UI:** Glassmorphism, animated mesh gradients, and editorial typography.
- **Digital ID Card:** Automatic QR code generation for student profiles.
- **Instant Scan:** Interactive QR scanner for book requests without page reloads.
- **Admin Dashboard:** High-end management oversight with real-time stats.
- **Role-based Login:** Separate, specialized portals for Students and Staff.

## Deployment on PythonAnywhere

1. **Clone the repository:**
   ```bash
   git clone https://github.com/senapatisubha1001/smartlibr.git
   ```

2. **Create a Virtual Environment:**
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 smartlib-env
   pip install -r requirements.txt
   ```

3. **Configure the Web App:**
   - In the PythonAnywhere "Web" tab, create a new web app using "Manual Configuration".
   - Set the **Source code** path to your project root.
   - Set the **Working directory** to your project root.
   - Set the **Virtualenv** path to `/home/yourusername/.virtualenvs/smartlib-env`.

4. **Update WSGI configuration:**
   Edit the WSGI configuration file in the Web tab and ensure it points to your project:
   ```python
   import os
   import sys
   path = '/home/yourusername/smartlibr'
   if path not in sys.path:
       sys.path.append(path)
   os.environ['DJANGO_SETTINGS_MODULE'] = 'library_system.settings'
   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```

5. **Static & Media Files:**
   - In the "Static files" section:
     - URL: `/static/` -> Directory: `/home/yourusername/smartlibr/staticfiles/`
     - URL: `/media/` -> Directory: `/home/yourusername/smartlibr/media/`
   - Run `python manage.py collectstatic` in the bash console.

6. **Database:**
   - Run `python manage.py migrate` and `python manage.py createsuperuser`.
