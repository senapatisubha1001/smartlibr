import base64
from io import BytesIO
from typing import Any

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import AuthenticationForm
from django.core.cache import cache
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.db.models import Q, Count

from .forms import BookRequestForm, StudentRegistrationForm
from .models import Book, BookRequest
from .utils import get_qr_code_base64


def get_admin_dashboard_context() -> dict[str, Any]:
    """Shared admin dashboard data for the dedicated view and the home page."""
    requests = BookRequest.objects.filter(
        status=BookRequest.Status.PENDING
    ).select_related('student', 'book')
    active_loans = BookRequest.objects.filter(
        status=BookRequest.Status.APPROVED,
        returned_time__isnull=True,
    ).select_related('student', 'book')

    return {
        'requests': requests,
        'active_loans': active_loans,
    }


def send_book_request_email(book_request, action, admin_comment=''):
    """Send email notification for book request actions."""
    if not book_request.student.email:
        return
    
    subject = ''
    message = ''
    
    if action == 'approved':
        subject = f'Book Request Approved: {book_request.book.title}'
        message = f"""
Dear {book_request.student.get_full_name() or book_request.student.username},

Your request for the book "{book_request.book.title}" by {book_request.book.author} has been APPROVED.

Book Details:
- Title: {book_request.book.title}
- Author: {book_request.book.author}
- ISBN: {book_request.book.isbn or 'N/A'}
- Issued Date: {book_request.issued_time.strftime('%B %d, %Y')}
- Due Date: {book_request.due_date.strftime('%B %d, %Y')}

Please return the book by the due date to avoid any penalties.

{'Admin Comment: ' + admin_comment if admin_comment else ''}

Best regards,
Library Management Team
        """
    elif action == 'denied':
        subject = f'Book Request Denied: {book_request.book.title}'
        message = f"""
Dear {book_request.student.get_full_name() or book_request.student.username},

We regret to inform you that your request for the book "{book_request.book.title}" by {book_request.book.author} has been DENIED.

{'Reason: ' + admin_comment if admin_comment else 'No reason provided.'}

You can submit a new request or contact the library for more information.

Best regards,
Library Management Team
        """
    elif action == 'returned':
        subject = f'Book Returned: {book_request.book.title}'
        message = f"""
Dear {book_request.student.get_full_name() or book_request.student.username},

Your book "{book_request.book.title}" has been successfully returned on {book_request.returned_time.strftime('%B %d, %Y')}.

Thank you for returning the book on time.

Best regards,
Library Management Team
        """
    
    if subject and message:
        send_mail(
            subject,
            message.strip(),
            settings.DEFAULT_FROM_EMAIL,
            [book_request.student.email],
            fail_silently=True,
        )


def signup_view(request: HttpRequest) -> HttpResponse:
    qr_code = None
    registered_user = None

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful. You are now logged in.')

            registered_user = user
            qr_data = (
                f'Student: {user.get_full_name() or user.username}\n'
                f'Roll No: {user.roll_no}\n'
                f'Email: {user.email}'
            )
            qr_code = get_qr_code_base64(qr_data, box_size=8, border=2)

            form = StudentRegistrationForm()
    else:
        form = StudentRegistrationForm()

    return render(request, 'library/signup.html', {
        'form': form,
        'qr_code': qr_code,
        'registered_user': registered_user,
    })


class LoginUser(LoginView):
    template_name = 'library/login.html'


class AdminLoginView(LoginView):
    template_name = 'library/admin_login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        user = form.get_user()
        if not user.is_staff:
            messages.error(self.request, 'This login is strictly for library staff only.')
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('admin_dashboard')

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.update({
            'login_heading': 'Admin Access',
            'login_title': 'Admin Login - SmartLib',
            'login_eyebrow': 'Admin Login',
            'login_description': 'Sign in with an admin username and password to open the admin dashboard.',
            'show_signup_prompt': False,
        })
        return context

    def get_success_url(self) -> str:
        return self.get_redirect_url() or self.request.GET.get('next') or self.request.POST.get('next') or '/dashboard/admin/'

    def form_valid(self, form: AuthenticationForm) -> HttpResponse:
        user = form.get_user()
        if not user.is_staff:
            form.add_error(None, 'This login is only for admin accounts.')
            return self.form_invalid(form)

        messages.success(self.request, f'Welcome back, {user.username}.')
        return super().form_valid(form)


class LogoutUser(LogoutView):
    next_page = 'home'


def home(request: HttpRequest) -> HttpResponse:
    # Category filtering
    selected_category = request.GET.get('category', '')
    books_qs = Book.objects.select_related('current_holder').all()
    if selected_category:
        books_qs = books_qs.filter(category=selected_category)
    
    # Dynamic statistics
    total_books = Book.objects.count()
    available_books = Book.objects.filter(available=True).count()
    pending_requests = BookRequest.objects.filter(status=BookRequest.Status.PENDING).count()
    active_loans = BookRequest.objects.filter(
        status=BookRequest.Status.APPROVED,
        returned_time__isnull=True
    ).count()
    capacity_percentage = round((active_loans / total_books * 100) if total_books > 0 else 0, 1)
    
    context = {
        'books': books_qs,
        'total_books': total_books,
        'available_books': available_books,
        'pending_requests': pending_requests,
        'active_loans': active_loans,
        'capacity_percentage': capacity_percentage,
        'categories': Book.Category.choices,
        'selected_category': selected_category,
    }

    if request.user.is_authenticated and request.user.is_staff:
        context.update(get_admin_dashboard_context())

    return render(request, 'library/home.html', context)


def book_detail(request: HttpRequest, pk: int) -> HttpResponse:
    book = cache.get(f'book_detail_{pk}')
    if book is None:
        book = get_object_or_404(Book, pk=pk)
        cache.set(f'book_detail_{pk}', book, timeout=getattr(settings, 'BOOK_DETAIL_CACHE_TIMEOUT', 600))  # 10 minutes default
    
    existing_request = None
    if request.user.is_authenticated:
        existing_request = BookRequest.objects.filter(student=request.user, book=book).order_by('-request_time').select_related('student', 'book').first()
    return render(request, 'library/book_detail.html', {
        'book': book,
        'existing_request': existing_request,
    })


def book_api_detail(request: HttpRequest, pk: int) -> JsonResponse:
    book = get_object_or_404(Book, pk=pk)
    return JsonResponse({
        'id': book.pk,
        'title': book.title,
        'author': book.author,
        'category': book.get_category_display(),
        'available': book.available,
        'url': book.get_absolute_url(),
        'request_url': reverse('request_book', kwargs={'pk': book.pk})
    })


@login_required
def request_book(request: HttpRequest, pk: int) -> HttpResponse:
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        if not book.available:
            messages.error(request, 'This book is not available at the moment.')
            return redirect('book_detail', pk=pk)

        existing = BookRequest.objects.filter(student=request.user, book=book, status__in=[BookRequest.Status.PENDING, BookRequest.Status.APPROVED]).exists()
        if existing:
            messages.info(request, 'You already have a pending or approved request for this book.')
            return redirect('book_detail', pk=pk)

        BookRequest.objects.create(student=request.user, book=book)
        messages.success(request, 'Book request submitted. The admin will review it soon.')
        return redirect('book_detail', pk=pk)

    form = BookRequestForm()
    return render(request, 'library/request_book.html', {'book': book, 'form': form})


@login_required
def issued_books(request: HttpRequest) -> HttpResponse:
    issued = BookRequest.objects.filter(student=request.user, status=BookRequest.Status.APPROVED, returned_time__isnull=True).select_related('student', 'book')
    return render(request, 'library/issued_books.html', {'issued': issued})


@login_required
def profile_view(request: HttpRequest) -> HttpResponse:
    return render(request, 'library/profile.html', {
        'student': request.user
    })


def staff_required(user: Any) -> bool:
    return user.is_active and user.is_staff


def admin_dashboard(request: HttpRequest) -> HttpResponse:
    if not request.user.is_authenticated or not request.user.is_staff:
        messages.info(request, 'Please log in with an admin account to view the admin dashboard.')
        return redirect(f"{reverse('admin_login')}?next={request.path}")

    dashboard_context = get_admin_dashboard_context()
    requests_qs = dashboard_context['requests']
    active_loans = dashboard_context['active_loans']

    # Real statistics
    today = timezone.now().date()
    approved_today = BookRequest.objects.filter(
        status=BookRequest.Status.APPROVED,
        issued_time__date=today,
    ).count()
    overdue_count = 0
    for loan in active_loans:
        if loan.is_overdue():
            overdue_count += 1

    if request.method == 'POST':
        action = request.POST.get('action')
        request_id = request.POST.get('request_id')
        admin_comment = request.POST.get('admin_comment', '')
        book_request = get_object_or_404(BookRequest, pk=request_id)

        if action == 'approve':
            book_request.status = BookRequest.Status.APPROVED
            book_request.issued_time = timezone.now()
            book_request.due_date = timezone.now() + timezone.timedelta(days=14)  # 2 weeks loan period
            book_request.book.available = False
            book_request.book.current_holder = book_request.student
            book_request.book.save()
            book_request.admin_comment = admin_comment
            book_request.save()
            messages.success(request, f'{book_request.book} issued to {book_request.student}.')
            
            # Send email notification
            send_book_request_email(book_request, 'approved', admin_comment)

        elif action == 'deny':
            book_request.status = BookRequest.Status.DENIED
            book_request.admin_comment = admin_comment
            book_request.save()
            messages.success(request, f'Request denied for {book_request.book}.')
            
            # Send email notification
            send_book_request_email(book_request, 'denied', admin_comment)

        elif action == 'return':
            book_request.status = BookRequest.Status.RETURNED
            book_request.returned_time = timezone.now()
            book_request.book.available = True
            book_request.book.current_holder = None
            book_request.book.save()
            book_request.save()
            messages.success(request, f'{book_request.book} marked as returned.')
            
            # Send email notification
            send_book_request_email(book_request, 'returned')

        return redirect('admin_dashboard')

    dashboard_context['approved_today'] = approved_today
    dashboard_context['overdue_count'] = overdue_count
    return render(request, 'library/admin_dashboard.html', dashboard_context)


@login_required
def student_dashboard(request: HttpRequest) -> HttpResponse:
    """Student dashboard showing profile, current loans, and request history."""
    student = request.user
    
    # Get current active loans
    active_loans = BookRequest.objects.filter(
        student=student,
        status=BookRequest.Status.APPROVED,
        returned_time__isnull=True
    ).select_related('book')
    
    # Get request history
    request_history = BookRequest.objects.filter(
        student=student
    ).select_related('book').order_by('-request_time')[:10]
    
    # Statistics
    total_requests = BookRequest.objects.filter(student=student).count()
    approved_count = BookRequest.objects.filter(student=student, status=BookRequest.Status.APPROVED).count()
    pending_count = BookRequest.objects.filter(student=student, status=BookRequest.Status.PENDING).count()
    returned_count = BookRequest.objects.filter(student=student, status=BookRequest.Status.RETURNED).count()
    
    context = {
        'student': student,
        'active_loans': active_loans,
        'request_history': request_history,
        'total_requests': total_requests,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'returned_count': returned_count,
    }
    
    return render(request, 'library/student_dashboard.html', context)


@login_required
def request_history(request: HttpRequest) -> HttpResponse:
    """Complete request history for student."""
    requests = BookRequest.objects.filter(
        student=request.user
    ).select_related('book').order_by('-request_time')
    
    return render(request, 'library/request_history.html', {'requests': requests})


def search_books(request: HttpRequest) -> HttpResponse:
    """Search books by title, author, or ISBN."""
    query = request.GET.get('q', '')
    books = Book.objects.none()
    
    if query:
        books = Book.objects.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(isbn__icontains=query)
        )
        cache.set(f'search_{query}', books, timeout=300)
    
    return render(request, 'library/search_results.html', {
        'books': books,
        'query': query,
    })


@login_required
def qr_scan_view(request: HttpRequest) -> HttpResponse:
    """QR Code scanner view."""
    return render(request, 'library/qr_scan.html')
