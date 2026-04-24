from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import StudentRegistrationForm
from .models import Book, BookRequest, StudentUser


@admin.register(StudentUser)
class StudentUserAdmin(UserAdmin):
    add_form = StudentRegistrationForm
    model = StudentUser
    list_display = ('username', 'email', 'first_name', 'last_name', 'roll_no', 'department', 'is_staff')
    fieldsets = list(UserAdmin.fieldsets or []) + [
        ('Student Details', {'fields': ('roll_no', 'phone_number', 'university', 'department')}),
    ]
    add_fieldsets = getattr(UserAdmin, 'add_fieldsets', []) or []
    add_fieldsets = list(add_fieldsets) + [
        ('Student Details', {'fields': ('roll_no', 'phone_number', 'university', 'department')}),
    ]


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'available', 'current_holder')
    search_fields = ('title', 'author', 'isbn')
    readonly_fields = ('qr_code_image',)


@admin.register(BookRequest)
class BookRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'book', 'status', 'request_time', 'issued_time', 'returned_time')
    list_filter = ('status',)
    search_fields = ('student__username', 'student__roll_no', 'book__title')
