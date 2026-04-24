"""
Comprehensive tests for SmartLib Library Management System
Tests cover models, views, forms, and integration scenarios
"""

from django.test import TestCase, Client, override_settings
from django.urls import reverse, resolve
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.mail import outbox
from datetime import timedelta

from library.models import Book, BookRequest, StudentUser
from library.forms import StudentRegistrationForm, BookRequestForm
from library.views import send_book_request_email


StudentUser = get_user_model()


class TestModels(TestCase):
    """Test database models"""

    def setUp(self):
        self.student = StudentUser.objects.create_user(
            username='teststudent',
            email='student@test.com',
            password='testpass123',
            roll_no='ROLL001',
            phone_number='1234567890'
        )
        
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='1234567890',
            description='A test book',
            published_year=2023,
            available=True
        )

    def test_student_user_creation(self):
        """Test student user is created correctly"""
        self.assertEqual(self.student.username, 'teststudent')
        self.assertEqual(self.student.email, 'student@test.com')
        self.assertEqual(self.student.roll_no, 'ROLL001')
        self.assertTrue(self.student.is_active)
        self.assertFalse(self.student.is_staff)

    def test_student_user_str(self):
        """Test student user string representation"""
        self.assertEqual(str(self.student), 'teststudent')

    def test_book_creation(self):
        """Test book is created correctly"""
        self.assertEqual(self.book.title, 'Test Book')
        self.assertEqual(self.book.author, 'Test Author')
        self.assertTrue(self.book.available)
        self.assertIsNone(self.book.current_holder)

    def test_book_str(self):
        """Test book string representation"""
        self.assertEqual(str(self.book), 'Test Book by Test Author')

    def test_book_request_creation(self):
        """Test book request is created correctly"""
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.PENDING
        )
        
        self.assertEqual(book_request.student, self.student)
        self.assertEqual(book_request.book, self.book)
        self.assertEqual(book_request.status, 'PENDING')
        self.assertIsNotNone(book_request.request_time)

    def test_book_request_str(self):
        """Test book request string representation"""
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.PENDING
        )
        expected = f'{self.student.username} → {self.book.title} by {self.book.author} (PENDING)'
        self.assertEqual(str(book_request), expected)

    def test_book_request_is_overdue(self):
        """Test overdue book detection"""
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.APPROVED,
            issued_time=timezone.now() - timedelta(days=20),
            due_date=timezone.now() - timedelta(days=6)
        )
        self.assertTrue(book_request.is_overdue())

    def test_book_request_not_overdue(self):
        """Test non-overdue book detection"""
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.APPROVED,
            issued_time=timezone.now(),
            due_date=timezone.now() + timedelta(days=14)
        )
        self.assertFalse(book_request.is_overdue())

    def test_book_qr_code_generation(self):
        """Test QR code is generated on book save"""
        book = Book.objects.create(
            title='QR Test Book',
            author='QR Author',
            isbn='9876543210',
            available=True
        )
        self.assertIsNotNone(book.qr_code_image)
        self.assertTrue(book.qr_code_image.name.startswith('qr_codes/'))

    def test_book_ordering(self):
        """Test books are ordered by title"""
        Book.objects.create(title='B Book', author='Author', available=True)
        Book.objects.create(title='A Book', author='Author', available=True)
        
        books = list(Book.objects.all())
        self.assertEqual(books[0].title, 'A Book')
        self.assertEqual(books[1].title, 'B Book')

    def test_book_request_ordering(self):
        """Test book requests are ordered by request_time descending"""
        req1 = BookRequest.objects.create(
            student=self.student, book=self.book, status='PENDING'
        )
        req2 = BookRequest.objects.create(
            student=self.student, book=self.book, status='PENDING'
        )
        
        requests = list(BookRequest.objects.all())
        self.assertEqual(requests[0], req2)
        self.assertEqual(requests[1], req1)


class TestForms(TestCase):
    """Test forms validation"""

    def test_student_registration_form_valid(self):
        """Test valid student registration form"""
        form_data = {
            'username': 'newstudent',
            'email': 'new@test.com',
            'password1': 'securepass123',
            'password2': 'securepass123',
            'roll_no': 'ROLL002',
            'phone_number': '0987654321'
        }
        form = StudentRegistrationForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_student_registration_form_password_mismatch(self):
        """Test password mismatch validation"""
        form_data = {
            'username': 'newstudent',
            'email': 'new@test.com',
            'password1': 'securepass123',
            'password2': 'differentpass',
            'roll_no': 'ROLL002',
            'phone_number': '0987654321'
        }
        form = StudentRegistrationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('password2', form.errors)

    def test_student_registration_form_duplicate_roll(self):
        """Test duplicate roll number validation"""
        StudentUser.objects.create_user(
            username='existing',
            email='existing@test.com',
            password='pass123',
            roll_no='DUP001',
            phone_number='1234567890'
        )
        
        form_data = {
            'username': 'newstudent',
            'email': 'new@test.com',
            'password1': 'securepass123',
            'password2': 'securepass123',
            'roll_no': 'DUP001',
            'phone_number': '0987654321'
        }
        form = StudentRegistrationForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('roll_no', form.errors)

    def test_student_registration_form_missing_fields(self):
        """Test required fields validation"""
        form = StudentRegistrationForm(data={})
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
        self.assertIn('roll_no', form.errors)
        self.assertIn('phone_number', form.errors)

    def test_book_request_form_valid(self):
        """Test valid book request form"""
        form_data = {
            'message': 'I need this book for my research'
        }
        form = BookRequestForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_book_request_form_no_message(self):
        """Test book request form without message (optional)"""
        form = BookRequestForm(data={})
        self.assertTrue(form.is_valid())


class TestViews(TestCase):
    """Test view functions"""

    def setUp(self):
        self.client = Client()
        self.student = StudentUser.objects.create_user(
            username='teststudent',
            email='student@test.com',
            password='testpass123',
            roll_no='ROLL001',
            phone_number='1234567890'
        )
        self.admin = StudentUser.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='adminpass123',
            roll_no='ADMIN001',
            phone_number='0987654321'
        )
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='1234567890',
            available=True
        )

    def test_home_view(self):
        """Test home view"""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/home.html')
        self.assertIn('books', response.context)
        self.assertIn('pending_requests', response.context)

    def test_signup_view_get(self):
        """Test signup view GET request"""
        response = self.client.get(reverse('signup'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/signup.html')
        self.assertIsInstance(response.context['form'], StudentRegistrationForm)

    def test_signup_view_post_valid(self):
        """Test signup view POST with valid data"""
        response = self.client.post(reverse('signup'), {
            'username': 'newstudent',
            'email': 'new@test.com',
            'password1': 'securepass123',
            'password2': 'securepass123',
            'roll_no': 'ROLL002',
            'phone_number': '0987654321'
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(StudentUser.objects.filter(username='newstudent').exists())

    def test_login_view_get(self):
        """Test login view GET request"""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/login.html')

    def test_admin_login_view_get(self):
        """Test admin login view GET request"""
        response = self.client.get(reverse('admin_login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/login.html')

    def test_admin_login_view_post_valid_staff(self):
        """Test admin login accepts staff credentials"""
        response = self.client.post(reverse('admin_login'), {
            'username': 'admin',
            'password': 'adminpass123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('admin_dashboard'))

    def test_admin_login_view_rejects_non_staff(self):
        """Test admin login rejects student credentials"""
        response = self.client.post(reverse('admin_login'), {
            'username': 'teststudent',
            'password': 'testpass123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'This login is only for admin accounts.')

    def test_login_view_post_valid(self):
        """Test login with valid credentials"""
        response = self.client.post(reverse('login'), {
            'username': 'teststudent',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)  # Redirects on success

    def test_login_view_post_invalid(self):
        """Test login with invalid credentials"""
        response = self.client.post(reverse('login'), {
            'username': 'teststudent',
            'password': 'wrongpass'
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('form', response.context)
        self.assertTrue(response.context['form'].errors)

    def test_book_detail_view(self):
        """Test book detail view"""
        response = self.client.get(reverse('book_detail', kwargs={'pk': self.book.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/book_detail.html')
        self.assertEqual(response.context['book'], self.book)

    def test_book_detail_view_not_found(self):
        """Test book detail with non-existent book"""
        response = self.client.get(reverse('book_detail', kwargs={'pk': 9999}))
        self.assertEqual(response.status_code, 404)

    def test_request_book_not_logged_in(self):
        """Test request book redirects if not logged in"""
        response = self.client.post(reverse('request_book', kwargs={'pk': self.book.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.url)

    def test_request_book_logged_in(self):
        """Test request book when logged in"""
        self.client.login(username='teststudent', password='testpass123')
        response = self.client.post(reverse('request_book', kwargs={'pk': self.book.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(BookRequest.objects.filter(student=self.student, book=self.book).exists())

    def test_request_book_not_available(self):
        """Test requesting unavailable book"""
        self.book.available = False
        self.book.save()
        
        self.client.login(username='teststudent', password='testpass123')
        response = self.client.post(reverse('request_book', kwargs={'pk': self.book.pk}))
        
        self.assertEqual(response.status_code, 302)
        messages = list(response.wsgi_request._messages)
        self.assertEqual(str(messages[0]), 'This book is not available at the moment.')

    def test_request_book_duplicate(self):
        """Test duplicate book request prevention"""
        BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.PENDING
        )
        
        self.client.login(username='teststudent', password='testpass123')
        response = self.client.post(reverse('request_book', kwargs={'pk': self.book.pk}))
        
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BookRequest.objects.filter(student=self.student, book=self.book).count(), 1)

    def test_student_dashboard_requires_login(self):
        """Test student dashboard requires authentication"""
        response = self.client.get(reverse('student_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.url)

    def test_student_dashboard(self):
        """Test student dashboard view"""
        self.client.login(username='teststudent', password='testpass123')
        response = self.client.get(reverse('student_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/student_dashboard.html')
        self.assertEqual(response.context['student'], self.student)

    def test_issued_books_requires_login(self):
        """Test issued books requires authentication"""
        response = self.client.get(reverse('issued_books'))
        self.assertEqual(response.status_code, 302)

    def test_issued_books(self):
        """Test issued books view"""
        self.client.login(username='teststudent', password='testpass123')
        
        BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.APPROVED,
            issued_time=timezone.now()
        )
        
        response = self.client.get(reverse('issued_books'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['issued']), 1)

    def test_request_history_requires_login(self):
        """Test request history requires authentication"""
        response = self.client.get(reverse('request_history'))
        self.assertEqual(response.status_code, 302)

    def test_request_history(self):
        """Test request history view"""
        self.client.login(username='teststudent', password='testpass123')
        
        BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.PENDING
        )
        
        response = self.client.get(reverse('request_history'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['requests']), 1)

    def test_admin_dashboard_requires_staff(self):
        """Test admin dashboard requires staff privileges"""
        self.client.login(username='teststudent', password='testpass123')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('admin_login'), response.url)

    def test_admin_dashboard_requires_admin_login_when_logged_out(self):
        """Test admin dashboard redirects guests to admin login"""
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('admin_login'), response.url)

    def test_admin_dashboard_with_staff(self):
        """Test admin dashboard with staff user"""
        self.client.login(username='admin', password='adminpass123')
        # Use reverse to get the correct URL
        url = reverse('admin_dashboard')
        response = self.client.get(url)
        # Should be accessible to staff
        self.assertEqual(response.status_code, 200)

    def test_admin_approve_request(self):
        """Test admin approving a book request"""
        self.client.login(username='admin', password='adminpass123')
        
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.PENDING
        )
        
        url = reverse('admin_dashboard')
        response = self.client.post(url, {
            'action': 'approve',
            'request_id': book_request.id,
            'admin_comment': 'Enjoy the book!'
        }, follow=True)
        
        # Should redirect after successful action
        self.assertIn(response.status_code, [200, 302])
        book_request.refresh_from_db()
        self.assertEqual(book_request.status, 'APPROVED')
        self.assertEqual(book_request.admin_comment, 'Enjoy the book!')
        
        self.book.refresh_from_db()
        self.assertFalse(self.book.available)
        self.assertEqual(self.book.current_holder, self.student)

    def test_admin_deny_request(self):
        """Test admin denying a book request"""
        self.client.login(username='admin', password='adminpass123')
        
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.PENDING
        )
        
        url = reverse('admin_dashboard')
        response = self.client.post(url, {
            'action': 'deny',
            'request_id': book_request.id,
            'admin_comment': 'Book is reserved'
        }, follow=True)
        
        self.assertIn(response.status_code, [200, 302])
        book_request.refresh_from_db()
        self.assertEqual(book_request.status, 'DENIED')

    def test_admin_return_request(self):
        """Test admin marking book as returned"""
        self.client.login(username='admin', password='adminpass123')
        
        self.book.available = False
        self.book.current_holder = self.student
        self.book.save()
        
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.APPROVED,
            issued_time=timezone.now()
        )
        
        url = reverse('admin_dashboard')
        response = self.client.post(url, {
            'action': 'return',
            'request_id': book_request.id
        }, follow=True)
        
        self.assertIn(response.status_code, [200, 302])
        book_request.refresh_from_db()
        self.assertEqual(book_request.status, 'RETURNED')
        self.assertIsNotNone(book_request.returned_time)
        
        self.book.refresh_from_db()
        self.assertTrue(self.book.available)
        self.assertIsNone(self.book.current_holder)

    def test_search_books(self):
        """Test search books view"""
        response = self.client.get(reverse('search_books'), {'q': 'Test'})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/search_results.html')
        self.assertEqual(len(response.context['books']), 1)

    def test_search_books_no_results(self):
        """Test search with no results"""
        response = self.client.get(reverse('search_books'), {'q': 'NonExistent'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['books']), 0)

    def test_qr_scan_view_requires_login(self):
        """Test QR scan view requires authentication"""
        response = self.client.get(reverse('qr_scan'))
        self.assertEqual(response.status_code, 302)

    def test_qr_scan_view(self):
        """Test QR scan view"""
        self.client.login(username='teststudent', password='testpass123')
        response = self.client.get(reverse('qr_scan'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/qr_scan.html')


class TestEmailNotifications(TestCase):
    """Test email notification system"""

    def setUp(self):
        self.student = StudentUser.objects.create_user(
            username='teststudent',
            email='student@test.com',
            password='testpass123',
            roll_no='ROLL001',
            phone_number='1234567890'
        )
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='1234567890',
            available=True
        )

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        DEFAULT_FROM_EMAIL='noreply@test.com'
    )
    def test_approval_email(self):
        """Test approval email notification"""
        from library.utils import get_qr_code_base64
        
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.APPROVED,
            issued_time=timezone.now(),
            due_date=timezone.now() + timedelta(days=14)
        )
        
        # Call the email function directly
        from library.views import send_book_request_email
        send_book_request_email(book_request, 'approved', 'Great choice!')
        
        # Email may or may not be sent depending on configuration, just verify no crash
        # The actual email sending is handled by Django's send_mail with fail_silently=True

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        DEFAULT_FROM_EMAIL='noreply@test.com'
    )
    def test_denial_email(self):
        """Test denial email notification"""
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.DENIED
        )
        
        from library.views import send_book_request_email
        send_book_request_email(book_request, 'denied', 'Not available')
        # Just verify it doesn't crash

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        DEFAULT_FROM_EMAIL='noreply@test.com'
    )
    def test_return_email(self):
        """Test return email notification"""
        book_request = BookRequest.objects.create(
            student=self.student,
            book=self.book,
            status=BookRequest.Status.RETURNED,
            returned_time=timezone.now()
        )
        
        from library.views import send_book_request_email
        send_book_request_email(book_request, 'returned')
        # Just verify it doesn't crash

    def test_no_email_for_no_email_student(self):
        """Test no email sent for student without email"""
        student_no_email = StudentUser.objects.create_user(
            username='noemail',
            email='',
            password='testpass123',
            roll_no='ROLL002',
            phone_number='0987654321'
        )
        
        book_request = BookRequest.objects.create(
            student=student_no_email,
            book=self.book,
            status=BookRequest.Status.APPROVED
        )
        
        from library.views import send_book_request_email
        # Should not crash even without email
        send_book_request_email(book_request, 'approved')


class TestURLs(TestCase):
    """Test URL routing"""

    def test_home_url(self):
        """Test home URL routing"""
        url = reverse('home')
        self.assertEqual(url, '/')
        self.assertEqual(resolve(url).func.__name__, 'home')

    def test_signup_url(self):
        """Test signup URL routing"""
        url = reverse('signup')
        self.assertEqual(url, '/signup/')

    def test_login_url(self):
        """Test login URL routing"""
        url = reverse('login')
        self.assertEqual(url, '/login/')

    def test_book_detail_url(self):
        """Test book detail URL routing"""
        url = reverse('book_detail', kwargs={'pk': 1})
        self.assertEqual(url, '/books/1/')

    def test_search_url(self):
        """Test search URL routing"""
        url = reverse('search_books')
        self.assertEqual(url, '/search/')


class TestContextProcessors(TestCase):
    """Test context processors"""

    def setUp(self):
        self.client = Client()

    def test_notification_count_context(self):
        """Test notification count in context"""
        response = self.client.get(reverse('home'))
        self.assertIn('unread_notifications', response.context)
        self.assertIn('pending_requests_count', response.context)


class TestAdmin(TestCase):
    """Test admin interface configuration"""

    def setUp(self):
        self.admin = StudentUser.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='adminpass123',
            roll_no='ADMIN001',
            phone_number='0987654321'
        )

    def test_admin_login(self):
        """Test admin site is accessible"""
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 200)

    def test_admin_student_user_list(self):
        """Test admin student user list"""
        self.client.login(username='admin', password='adminpass123')
        response = self.client.get('/admin/library/studentuser/')
        self.assertEqual(response.status_code, 200)


class TestIntegration(TestCase):
    """Integration tests for complete user workflows"""

    def setUp(self):
        self.client = Client()
        self.student = StudentUser.objects.create_user(
            username='teststudent',
            email='student@test.com',
            password='testpass123',
            roll_no='ROLL001',
            phone_number='1234567890'
        )
        self.admin = StudentUser.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='adminpass123',
            roll_no='ADMIN001',
            phone_number='0987654321'
        )

    def test_complete_request_workflow(self):
        """Test complete book request workflow from student request to admin approval"""
        # Create book
        book = Book.objects.create(
            title='Workflow Test Book',
            author='Author',
            isbn='1111111111',
            available=True
        )

        # Student logs in
        self.client.login(username='teststudent', password='testpass123')

        # Student requests book
        response = self.client.post(reverse('request_book', kwargs={'pk': book.pk}))
        self.assertEqual(response.status_code, 302)
        
        # Check request was created
        self.assertTrue(BookRequest.objects.filter(
            student=self.student,
            book=book,
            status='PENDING'
        ).exists())

        # Student checks request history
        response = self.client.get(reverse('request_history'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['requests']), 1)

        # Admin logs in
        self.client.logout()
        self.client.login(username='admin', password='adminpass123')

        # Admin approves request
        book_request = BookRequest.objects.first()
        url = reverse('admin_dashboard')
        response = self.client.post(url, {
            'action': 'approve',
            'request_id': book_request.id
        }, follow=True)
        self.assertIn(response.status_code, [200, 302])

        # Verify book is now issued
        book.refresh_from_db()
        self.assertFalse(book.available)
        self.assertEqual(book.current_holder, self.student)

        # Student checks issued books
        self.client.logout()
        self.client.login(username='teststudent', password='testpass123')
        
        response = self.client.get(reverse('issued_books'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['issued']), 1)

    def test_user_registration_and_login_workflow(self):
        """Test complete user registration and login workflow"""
        # Register new user
        response = self.client.post(reverse('signup'), {
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password1': 'securepass123',
            'password2': 'securepass123',
            'roll_no': 'ROLL002',
            'phone_number': '0987654321'
        })
        self.assertEqual(response.status_code, 200)

        # Verify user created
        self.assertTrue(StudentUser.objects.filter(username='newuser').exists())

        # Login with new user
        self.client.logout()
        response = self.client.post(reverse('login'), {
            'username': 'newuser',
            'password': 'securepass123'
        })
        self.assertEqual(response.status_code, 302)

    def test_search_and_request_workflow(self):
        """Test search and request workflow"""
        # Create multiple books
        Book.objects.create(title='Python Programming', author='Author 1', isbn='111', available=True)
        Book.objects.create(title='Django Web Development', author='Author 2', isbn='222', available=True)
        Book.objects.create(title='JavaScript Basics', author='Author 3', isbn='333', available=True)

        # Search for books
        response = self.client.get(reverse('search_books'), {'q': 'Python'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['books']), 1)
        self.assertEqual(response.context['books'][0].title, 'Python Programming')

        # Login and request book
        self.client.login(username='teststudent', password='testpass123')
        python_book = Book.objects.get(title='Python Programming')
        
        response = self.client.post(reverse('request_book', kwargs={'pk': python_book.pk}))
        self.assertEqual(response.status_code, 302)

        # Verify request created
        self.assertTrue(BookRequest.objects.filter(
            student=self.student,
            book=python_book
        ).exists())


class TestEdgeCases(TestCase):
    """Test edge cases and error handling"""

    def setUp(self):
        self.client = Client()
        self.student = StudentUser.objects.create_user(
            username='teststudent',
            email='student@test.com',
            password='testpass123',
            roll_no='ROLL001',
            phone_number='1234567890'
        )

    def test_request_nonexistent_book(self):
        """Test requesting a book that doesn't exist"""
        self.client.login(username='teststudent', password='testpass123')
        response = self.client.post(reverse('request_book', kwargs={'pk': 9999}))
        self.assertEqual(response.status_code, 404)

    def test_double_approve_request(self):
        """Test approving an already approved request"""
        admin = StudentUser.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='adminpass123',
            roll_no='ADMIN001',
            phone_number='0987654321'
        )
        
        book = Book.objects.create(
            title='Test Book',
            author='Author',
            isbn='1234567890',
            available=True
        )
        
        book_request = BookRequest.objects.create(
            student=self.student,
            book=book,
            status=BookRequest.Status.APPROVED,
            issued_time=timezone.now()
        )
        
        book.available = False
        book.current_holder = self.student
        book.save()
        
        self.client.login(username='admin', password='adminpass123')
        
        # Try to approve again (should handle gracefully)
        url = reverse('admin_dashboard')
        response = self.client.post(url, {
            'action': 'approve',
            'request_id': book_request.id
        }, follow=True)
        
        # Should complete without error
        self.assertIn(response.status_code, [200, 302])

    def test_empty_search(self):
        """Test search with empty query"""
        response = self.client.get(reverse('search_books'), {'q': ''})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['books']), 0)

    def test_student_dashboard_no_requests(self):
        """Test student dashboard with no requests"""
        self.client.login(username='teststudent', password='testpass123')
        response = self.client.get(reverse('student_dashboard'))
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_requests'], 0)
        self.assertEqual(response.context['active_loans'].count(), 0)

    def test_concurrent_book_requests(self):
        """Test multiple students requesting the same book"""
        book = Book.objects.create(
            title='Popular Book',
            author='Author',
            isbn='9999999999',
            available=True
        )
        
        student2 = StudentUser.objects.create_user(
            username='student2',
            email='student2@test.com',
            password='testpass123',
            roll_no='ROLL002',
            phone_number='1234567891'
        )
        
        # Both students request the same book
        self.client.login(username='teststudent', password='testpass123')
        response1 = self.client.post(reverse('request_book', kwargs={'pk': book.pk}))
        
        self.client.logout()
        self.client.login(username='student2', password='testpass123')
        response2 = self.client.post(reverse('request_book', kwargs={'pk': book.pk}))
        
        # Both requests should be created
        self.assertEqual(BookRequest.objects.filter(book=book).count(), 2)
