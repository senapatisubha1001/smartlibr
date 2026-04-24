"""
Django management command to create sample data for testing
Usage: python manage.py setup_sample_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from library.models import Book

StudentUser = get_user_model()


class Command(BaseCommand):
    help = 'Creates sample admin user and sample books for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Starting sample data creation...'))

        # Create admin user if not exists
        if not StudentUser.objects.filter(username='admin').exists():
            admin = StudentUser.objects.create_superuser(
                username='admin',
                email='admin@library.com',
                password='admin123',
                first_name='Admin',
                last_name='User',
                roll_no='ADMIN001',
                phone_number='+1234567890',
                university='Library University',
                department='Administration',
                is_staff=True,
                is_superuser=True
            )
            self.stdout.write(self.style.SUCCESS('✓ Created admin user (username: admin, password: admin123)'))
        else:
            self.stdout.write(self.style.WARNING('⚠ Admin user already exists'))

        # Create sample student if not exists
        if not StudentUser.objects.filter(username='student1').exists():
            student = StudentUser.objects.create_user(
                username='student1',
                email='student1@example.com',
                password='student123',
                first_name='John',
                last_name='Doe',
                roll_no='STU001',
                phone_number='+1234567891',
                university='Test University',
                department='Computer Science'
            )
            self.stdout.write(self.style.SUCCESS('✓ Created sample student (username: student1, password: student123)'))
        else:
            self.stdout.write(self.style.WARNING('⚠ Sample student already exists'))

        # Create sample books
        sample_books = [
            {
                'title': 'Python Crash Course',
                'author': 'Eric Matthes',
                'isbn': '978-1593279288'
            },
            {
                'title': 'Django for Beginners',
                'author': 'William S. Vincent',
                'isbn': '978-1735467603'
            },
            {
                'title': 'Clean Code',
                'author': 'Robert C. Martin',
                'isbn': '978-0132350884'
            },
            {
                'title': 'Design Patterns',
                'author': 'Gang of Four',
                'isbn': '978-0201633610'
            },
            {
                'title': 'The Pragmatic Programmer',
                'author': 'David Thomas & Andrew Hunt',
                'isbn': '978-0135957059'
            },
            {
                'title': 'Introduction to Algorithms',
                'author': 'Thomas H. Cormen',
                'isbn': '978-0262033848'
            },
        ]

        created_count = 0
        for book_data in sample_books:
            if not Book.objects.filter(title=book_data['title']).exists():
                Book.objects.create(**book_data)
                created_count += 1

        if created_count > 0:
            self.stdout.write(self.style.SUCCESS(f'✓ Created {created_count} sample books'))
        else:
            self.stdout.write(self.style.WARNING('⚠ All sample books already exist'))

        self.stdout.write(self.style.SUCCESS('\n✅ Sample data setup complete!'))
        self.stdout.write(self.style.WARNING('\nLogin Credentials:'))
        self.stdout.write(self.style.SUCCESS('  Admin: username=admin, password=admin123'))
        self.stdout.write(self.style.SUCCESS('  Student: username=student1, password=student123'))
        self.stdout.write(self.style.WARNING('\nStart the server with: python manage.py runserver'))
        self.stdout.write(self.style.WARNING('Then visit: http://127.0.0.1:8000\n'))
