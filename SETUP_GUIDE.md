# SmartLib - Library Management System Setup Guide

A comprehensive Django-based library management system with QR code functionality, built with a modern dark-themed interface.

## Features

### For Students
- **User Registration**: Sign up with name, university roll number, phone, email, and department
- **QR Code Scanning**: Scan book QR codes to quickly request books
- **Book Search**: Search books by title, author, or ISBN
- **Request Management**: Request books and track request status
- **Student Dashboard**: View profile, active loans, and request history
- **Request History**: Complete history of all book requests with status tracking

### For Administrators
- **Admin Dashboard**: Manage pending requests and active loans
- **Approve/Deny Requests**: Review and process student book requests
- **Track Returns**: Mark books as returned
- **QR Code Generation**: Automatic QR code generation for each book
- **Due Date Management**: 14-day loan period with overdue tracking

### System Features
- **Automatic QR Codes**: Each book gets a unique QR code linking to its detail page
- **Status Tracking**: PENDING → APPROVED → RETURNED workflow
- **Responsive Design**: Mobile-friendly modern interface
- **Caching**: Optimized performance with Django caching

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Install Dependencies
```bash
cd "D:\gemini cli vs codium\projects\test"
.venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Run Migrations
```bash
python manage.py migrate
```

### Step 3: Create Admin User
Create a superuser to access the admin panel:
```bash
python manage.py createsuperuser
```
Follow the prompts to create an admin account.

### Step 4: Create Sample Books (Optional)
You can add books through the Django admin panel at `/admin/` or use the shell:
```bash
python manage.py shell
```
```python
from library.models import Book
Book.objects.create(title="Python Programming", author="John Smith", isbn="978-1234567890")
Book.objects.create(title="Django Web Development", author="Jane Doe", isbn="978-0987654321")
exit()
```

### Step 5: Run Development Server
```bash
python manage.py runserver
```

The application will be available at: `http://127.0.0.1:8000`

## Usage Guide

### For Students

1. **Register**: Go to `/signup/` and create an account with your student details
2. **Browse Books**: Visit the homepage to see all available books
3. **Search Books**: Use the search bar to find books by title, author, or ISBN
4. **Request Books**: 
   - Click on a book to view details
   - Click "Request Book" to submit a request
   - OR use the QR scanner to scan a book's QR code
5. **Track Requests**: 
   - Visit your dashboard at `/student/dashboard/`
   - View active loans at `/student/issued/`
   - See complete history at `/student/history/`

### For Administrators

1. **Login**: Access admin panel at `/admin/` with superuser credentials
2. **Manage Requests**: Go to `/admin/dashboard/` to:
   - View all pending requests
   - Approve or deny requests
   - Track active loans
   - Mark books as returned
3. **Add Books**: Use Django admin at `/admin/library/book/` to add new books (QR codes auto-generate)

### QR Code Scanning

1. Click the "Scan QR Code" button in the sidebar or header
2. Allow camera access when prompted
3. Point camera at a book's QR code
4. Once scanned, you'll be redirected to request that book

## URL Routes

### Public URLs
- `/` - Home page (book catalog)
- `/signup/` - Student registration
- `/login/` - Student login
- `/search/` - Search books
- `/books/<id>/` - Book detail page

### Student URLs (Requires Login)
- `/student/dashboard/` - Student dashboard
- `/student/issued/` - Active loans
- `/student/history/` - Request history
- `/books/<id>/request/` - Request a book
- `/scan/` - QR code scanner

### Admin URLs (Requires Staff Access)
- `/admin/` - Django admin panel
- `/admin/dashboard/` - Custom admin dashboard for managing requests

## Database Models

### StudentUser
- Custom user model with student-specific fields
- Fields: username, first_name, last_name, email, roll_no, phone_number, university, department

### Book
- Book catalog entries
- Fields: title, author, isbn, available, current_holder, qr_code_image

### BookRequest
- Book request records
- Fields: student, book, status, request_time, admin_comment, issued_time, returned_time, due_date
- Status choices: PENDING, APPROVED, DENIED, RETURNED

## Technology Stack

- **Backend**: Django 4.2+
- **Database**: SQLite (default)
- **Frontend**: HTML, Tailwind CSS, JavaScript
- **QR Code**: qrcode library
- **QR Scanner**: html5-qrcode JavaScript library
- **Icons**: Material Symbols

## Project Structure

```
test/
├── library/                  # Main application
│   ├── models.py            # Database models
│   ├── views.py             # View functions
│   ├── urls.py              # URL routing
│   ├── forms.py             # Django forms
│   ├── admin.py             # Admin configuration
│   ├── utils.py             # QR code utilities
│   └── templates/library/   # HTML templates
│       ├── base.html        # Base template
│       ├── home.html        # Homepage
│       ├── signup.html      # Registration
│       ├── login.html       # Login page
│       ├── book_detail.html # Book details
│       ├── student_dashboard.html # Student dashboard
│       ├── request_history.html     # Request history
│       ├── search_results.html      # Search results
│       ├── qr_scan.html             # QR scanner
│       └── admin_dashboard.html     # Admin panel
├── library_system/          # Django project settings
├── static/                  # Static files
│   ├── css/
│   │   ├── premium.css
│   │   └── enhanced.css
│   └── js/
│       └── qr-scanner.js
├── media/                   # Uploaded files (QR codes)
└── manage.py
```

## Troubleshooting

### QR Scanner Not Working
- Ensure you're using HTTPS or localhost (required for camera access)
- Check browser permissions for camera access
- Try using Chrome or Edge for best compatibility

### Books Not Showing
- Make sure you've added books through the admin panel
- Check that the database has been migrated: `python manage.py migrate`

### Static Files Not Loading
- Run: `python manage.py collectstatic`
- Ensure DEBUG=True in settings.py for development

## Support

For issues or questions, check the Django documentation or review the code comments.
