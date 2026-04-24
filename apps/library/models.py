import os
from io import BytesIO
from typing import Any

from django.conf import settings
from django.core.files import File
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import AbstractUser


class StudentUser(AbstractUser):
    roll_no = models.CharField(max_length=50, unique=True)
    phone_number = models.CharField(max_length=20)
    university = models.CharField(max_length=150, blank=True)
    department = models.CharField(max_length=150, blank=True)
    qr_code_image = models.ImageField(upload_to='student_qrs/', blank=True, null=True)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        if is_new or not self.qr_code_image:
            import qrcode
            from django.core.files import File
            from io import BytesIO

            qr_data = (
                f'Student: {self.get_full_name() or self.username}\n'
                f'Roll No: {self.roll_no}\n'
                f'University: {self.university}\n'
                f'SMARTLIB-PROFILE-ID: {self.pk}'
            )
            
            qr = qrcode.QRCode(version=1, box_size=10, border=4)
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            
            filename = f'student_{self.pk}_qr.png'
            self.qr_code_image.save(filename, File(buffer), save=False)
            buffer.close()
            super().save(update_fields=['qr_code_image'])

    def __str__(self) -> str:
        full_name = self.get_full_name()
        return full_name if full_name else self.username


class Book(models.Model):
    class Category(models.TextChoices):
        COMPUTER_SCIENCE = 'CS', _('Computer Science')
        PYTHON = 'PY', _('Python')
        WEB_DEV = 'WD', _('Web Development')
        DATA_SCIENCE = 'DS', _('Data Science')
        SOFTWARE_ENG = 'SE', _('Software Engineering')
        GENERAL = 'GN', _('General Programming')

    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    isbn = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True, default='', help_text='Brief description of the book')
    published_year = models.PositiveIntegerField(null=True, blank=True, help_text='Year of publication')
    category = models.CharField(
        max_length=2,
        choices=Category.choices,
        default=Category.GENERAL,
        help_text='Book category',
    )
    cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True, help_text='Book cover image')
    available = models.BooleanField(default=True)
    current_holder = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='borrowed_books',
    )
    qr_code_image = models.ImageField(upload_to='qr_codes/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        ordering = ['title']

    def get_absolute_url(self) -> str:
        return reverse('book_detail', kwargs={'pk': self.pk})

    def qr_code_data(self) -> str:
        return self.get_absolute_url()

    def save(self, *args: Any, **kwargs: Any) -> None:
        created = self.pk is None
        super().save(*args, **kwargs)

        if not self.qr_code_image:
            try:
                from .utils import generate_qr_code
            except ImportError:
                return

            buffer = generate_qr_code(
                self.qr_code_data(),
                box_size=10,
                border=4,
                fill_color='black',
                back_color='white'
            )

            filename = f'book_{self.pk}_qr.png'
            self.qr_code_image.save(filename, File(buffer), save=False)
            buffer.close()
            super().save(update_fields=['qr_code_image'])

    def __str__(self) -> str:
        return f'{self.title} by {self.author}'


class BookRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        APPROVED = 'APPROVED', _('Approved')
        DENIED = 'DENIED', _('Denied')
        RETURNED = 'RETURNED', _('Returned')

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='book_requests')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='requests')
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)  # type: ignore
    request_time = models.DateTimeField(auto_now_add=True)
    admin_comment = models.TextField(blank=True)
    issued_time = models.DateTimeField(null=True, blank=True)
    returned_time = models.DateTimeField(null=True, blank=True)
    due_date = models.DateTimeField(null=True, blank=True, help_text='Expected return date')

    class Meta:
        ordering = ['-request_time']

    def __str__(self) -> str:
        return f'{self.student} → {self.book} ({self.status})'

    def is_overdue(self) -> bool:
        """Check if the book is overdue for return."""
        if self.due_date and self.returned_time is None:
            from django.utils import timezone
            return timezone.now() > self.due_date
        return False
