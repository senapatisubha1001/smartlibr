# SmartLib - Library Management System

A modern, feature-rich library management system built with Django for efficient book borrowing, tracking, and management.

## Project Overview

**SmartLib** is a comprehensive library management solution designed for educational institutions. It provides a seamless experience for students to browse, request, and manage book loans, while giving librarians powerful tools to handle approvals and track inventory.

### Key Features

- **Student Portal**
  - Browse available books with advanced search
  - Request books with QR code scanning
  - Track active loans and request history
  - Personal dashboard with profile management

- **Admin Dashboard**
  - Approve/deny book requests
  - Manage active loans
  - Track library statistics
  - Monitor pending requests

- **Modern UI/UX**
  - Responsive design for all devices
  - Dark theme with smooth animations
  - QR code integration for quick access
  - Real-time notifications

## Technology Stack

- **Backend:** Django 4.x
- **Database:** SQLite3 (default)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Authentication:** Django's built-in auth system
- **QR Code:** html5-qrcode library

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

1. **Clone the repository**
   ```bash
   cd test
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser (admin)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open your browser and navigate to: `http://localhost:8000`
   - Admin panel: `http://localhost:8000/admin`

## Project Structure

```
test/
├── library/                    # Main application
│   ├── migrations/            # Database migrations
│   ├── templates/library/     # HTML templates
│   ├── admin.py              # Admin configurations
│   ├── forms.py              # Django forms
│   ├── models.py             # Database models
│   ├── urls.py               # URL routing
│   ├── views.py              # View logic
│   └── tests.py              # Unit tests
├── library_system/           # Project settings
│   ├── settings.py           # Django settings
│   └── urls.py               # Project URLs
├── static/                   # Static files
│   ├── css/                  # Stylesheets
│   └── js/                   # JavaScript files
├── media/                    # User uploads
├── manage.py                 # Django management script
└── requirements.txt          # Python dependencies
```

## User Roles

### Students
- Register and create account
- Browse and search book catalog
- Request books for borrowing
- View loan history and active loans
- Update profile information

### Administrators
- Manage book inventory
- Approve/deny book requests
- Issue and return books
- View library statistics
- Manage user accounts

## Database Models

- **Book:** Stores book information (title, author, ISBN, availability)
- **StudentUser:** Extended user model for students
- **BookRequest:** Tracks book requests and their status
- **BookIssue:** Manages active loans and returns

## Features in Detail

### Book Management
- Add, edit, and delete books
- Track book availability
- Search by title, author, or ISBN
- Categorize books

### Request Workflow
1. Student browses catalog
2. Student requests a book
3. Admin reviews request
4. Admin approves/denies
5. Book is issued upon approval
6. Student returns book after use

### QR Code Integration
- Generate unique QR codes for students
- Quick book lookup via QR scanning
- Streamlined check-in/check-out process

## Configuration

### Email Settings (Optional)
Edit `library_system/settings.py` to configure email:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-password'
DEFAULT_FROM_EMAIL = 'noreply@smartlib.com'
```

### Static Files
Static files are stored in the `static/` directory. For production, run:
```bash
python manage.py collectstatic
```

## PythonAnywhere Deployment

This project is now configured for PythonAnywhere deployment (`STATIC_ROOT` + env-based production settings).

### 1. Create web app and virtualenv

In PythonAnywhere:
- Go to **Web** tab -> **Add a new web app**
- Choose **Manual configuration** (pick your Python version)

In a PythonAnywhere Bash console:
```bash
cd ~
git clone https://github.com/senapatisubha1001/SMARTLIB.git
cd SMARTLIB
mkvirtualenv --python=/usr/bin/python3.10 smartlib-venv
workon smartlib-venv
pip install -r requirements.txt
```

### 2. Configure WSGI file

Open `/var/www/<your-username>_pythonanywhere_com_wsgi.py` and use:
```python
import os
import sys

project_home = "/home/<your-username>/SMARTLIB"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.environ["DJANGO_SETTINGS_MODULE"] = "library_system.settings"
os.environ["SECRET_KEY"] = "change-to-a-long-random-secret-key"
os.environ["DEBUG"] = "False"
os.environ["ALLOWED_HOSTS"] = "<your-username>.pythonanywhere.com"
os.environ["CSRF_TRUSTED_ORIGINS"] = "https://<your-username>.pythonanywhere.com"
os.environ["SECURE_SSL_REDIRECT"] = "True"
os.environ["SESSION_COOKIE_SECURE"] = "True"
os.environ["CSRF_COOKIE_SECURE"] = "True"

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### 3. Run Django setup

```bash
cd ~/SMARTLIB
workon smartlib-venv
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

### 4. Configure static/media mappings (Web tab)

- URL: `/static/` -> Directory: `/home/<your-username>/SMARTLIB/staticfiles`
- URL: `/media/` -> Directory: `/home/<your-username>/SMARTLIB/media`

### 5. Reload and test

- Click **Reload** in PythonAnywhere Web tab
- Open: `https://<your-username>.pythonanywhere.com/`
- Admin: `https://<your-username>.pythonanywhere.com/admin/`

## Testing

Run the test suite:
```bash
python manage.py test
```

## Customization

### Changing the Project Name
Update instances of "SmartLib" in:
- `library/templates/library/base.html`
- `library/templates/library/*/` (all template files)
- `library_system/settings.py`

### Modifying Departments
Edit `library/forms.py` to update department choices:
```python
'department': forms.Select(choices=[
    ('', 'Select Department'),
    ('computer_science', 'Computer Science'),
    # Add more departments here
])
```

## Troubleshooting

### Common Issues

1. **Database errors**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

2. **Static files not loading**
   - Check `STATIC_URL` and `STATICFILES_DIRS` in settings.py
   - Run `python manage.py collectstatic`

3. **Permission errors**
   - Ensure the user has proper permissions
   - Check Django admin for user permissions

## Project Information

- **Project Name:** SmartLib - Library Management System
- **Type:** Final Year Project
- **Framework:** Django (Python)
- **Database:** SQLite3
- **Development Status:** Complete

## Future Enhancements

- Email notifications for due dates
- Advanced reporting and analytics
- Bulk book import/export
- Mobile application
- Integration with library barcode systems

## License

This project is developed for educational purposes.

## Support

For issues or questions, please refer to the project documentation or contact the development team.

---

**Note:** This is a final year project demonstrating practical implementation of web development concepts and library management workflows.
