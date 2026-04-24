from django.urls import path

from .views import (
    AdminLoginView, LoginUser, LogoutUser, admin_dashboard, book_detail, home, issued_books,
    request_book, signup_view, student_dashboard, request_history, 
    search_books, qr_scan_view, profile_view, book_api_detail
)

urlpatterns = [
    path('', home, name='home'),
    path('signup/', signup_view, name='signup'),
    path('login/', LoginUser.as_view(), name='login'),
    path('logout/', LogoutUser.as_view(), name='logout'),
    path('dashboard/admin/login/', AdminLoginView.as_view(), name='admin_login'),
    path('books/<int:pk>/', book_detail, name='book_detail'),
    path('api/books/<int:pk>/', book_api_detail, name='book_api_detail'),
    path('books/<int:pk>/request/', request_book, name='request_book'),
    path('student/issued/', issued_books, name='issued_books'),
    path('student/dashboard/', student_dashboard, name='student_dashboard'),
    path('student/profile/', profile_view, name='profile'),
    path('student/history/', request_history, name='request_history'),
    path('search/', search_books, name='search_books'),
    path('scan/', qr_scan_view, name='qr_scan'),
    path('dashboard/admin/', admin_dashboard, name='admin_dashboard'),
]
