import os
import sys
import django
from pathlib import Path
from django.core.files import File
from io import BytesIO

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / 'apps'))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_system.settings')
django.setup()

from library.models import Book

def seed_books():
    books_data = [
        {
            "title": "Clean Code: A Handbook of Agile Software Craftsmanship",
            "author": "Robert C. Martin",
            "isbn": "978-0132350884",
            "category": "SE",
            "description": "Even bad code can function. But if code isn't clean, it can bring a development organization to its knees. Every year, countless hours and significant resources are lost because of poorly written code. This book teaches you how to write code that is clean, readable, and maintainable.",
            "published_year": 2008,
            "available": True
        },
        {
            "title": "Design Patterns: Elements of Reusable Object-Oriented Software",
            "author": "Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides",
            "isbn": "978-0201633610",
            "category": "CS",
            "description": "Capturing a wealth of experience about the design of object-oriented software, four top-notch designers present a catalog of simple and succinct solutions to commonly occurring design problems.",
            "published_year": 1994,
            "available": True
        },
        {
            "title": "The Pragmatic Programmer: Your Journey to Mastery",
            "author": "David Thomas, Andrew Hunt",
            "isbn": "978-0135957059",
            "category": "SE",
            "description": "The Pragmatic Programmer is one of those rare tech books you'll read, re-read, and read again over the years. Whether you're new to the field or an experienced practitioner, you'll come away with fresh insights each and every time.",
            "published_year": 2019,
            "available": True
        },
        {
            "title": "Grokking Algorithms",
            "author": "Aditya Bhargava",
            "isbn": "978-1617292231",
            "category": "CS",
            "description": "Grokking Algorithms is a fully illustrated, friendly guide that teaches you how to apply common algorithms to the practical problems you face every day as a programmer.",
            "published_year": 2016,
            "available": True
        },
        {
            "title": "Django for Professionals: Production websites with Python & Django",
            "author": "William S. Vincent",
            "isbn": "978-1093556064",
            "category": "PY",
            "description": "A comprehensive guide to building production-ready web applications using Django. It covers everything from setting up a local development environment to deploying a scalable architecture.",
            "published_year": 2020,
            "available": True
        },
        {
            "title": "Fluent Python: Clear, Concise, and Effective Programming",
            "author": "Luciano Ramalho",
            "isbn": "978-1491946008",
            "category": "PY",
            "description": "Python's simplicity lets you become productive quickly, but this often means you aren't using everything it has to offer. With this hands-on guide, you'll learn how to write effective, idiomatic Python code.",
            "published_year": 2015,
            "available": True
        },
        {
            "title": "Automate the Boring Stuff with Python",
            "author": "Al Sweigart",
            "isbn": "978-1593279929",
            "category": "PY",
            "description": "Practical programming for total beginners. Learn how to use Python to write programs that do in minutes what would take you hours to do by hand—no prior programming experience required.",
            "published_year": 2019,
            "available": True
        },
        {
            "title": "JavaScript: The Good Parts",
            "author": "Douglas Crockford",
            "isbn": "978-0596517748",
            "category": "WD",
            "description": "Most programming languages contain good and bad parts, but JavaScript has more than its share of the bad. This authoritative book scrapes away these bad features to reveal a subset of JavaScript that's more reliable and maintainable.",
            "published_year": 2008,
            "available": True
        },
        {
            "title": "HTML and CSS: Design and Build Websites",
            "author": "Jon Duckett",
            "isbn": "978-1118008188",
            "category": "WD",
            "description": "A full-color introduction to the basics of HTML and CSS. Every page introduces a new topic in a simple, visual format with helpful code examples and clear explanations.",
            "published_year": 2011,
            "available": True
        },
        {
            "title": "Python for Data Analysis",
            "author": "Wes McKinney",
            "isbn": "978-1098104030",
            "category": "DS",
            "description": "Get complete instructions for manipulating, processing, cleaning, and crunching datasets in Python. Updated for Python 3.10 and pandas 1.4, this third edition is packed with practical case studies.",
            "published_year": 2022,
            "available": True
        },
        {
            "title": "Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow",
            "author": "Aurelien Geron",
            "isbn": "978-1098125974",
            "category": "DS",
            "description": "Through a series of recent breakthroughs, deep learning has boosted the entire field of machine learning. This practical book shows you how to build intelligent systems using simple, efficient tools.",
            "published_year": 2022,
            "available": True
        },
        {
            "title": "The Mythical Man-Month: Essays on Software Engineering",
            "author": "Frederick P. Brooks Jr.",
            "isbn": "978-0201835953",
            "category": "SE",
            "description": "Few books on software project management have been as influential and timeless as The Mythical Man-Month. With a blend of software engineering facts and thought-provoking opinions, this anniversary edition is a must-read.",
            "published_year": 1995,
            "available": True
        },
        {
            "title": "Code Complete: A Practical Handbook of Software Construction",
            "author": "Steve McConnell",
            "isbn": "978-0735619678",
            "category": "SE",
            "description": "Widely considered one of the best practical guides to programming, Steve McConnell's original CODE COMPLETE has been helping developers write better software for more than a decade.",
            "published_year": 2004,
            "available": True
        },
        {
            "title": "Structure and Interpretation of Computer Programs",
            "author": "Harold Abelson, Gerald Jay Sussman",
            "isbn": "978-0262510875",
            "category": "CS",
            "description": "Structure and Interpretation of Computer Programs has had a dramatic impact on computer science curricula. This classic text teaches fundamental principles of computer programming.",
            "published_year": 1996,
            "available": True
        },
    ]

    print("Starting database seed process...")
    created_count = 0
    
    for data in books_data:
        if not Book.objects.filter(isbn=data['isbn']).exists():
            book = Book(**data)
            book.save()  # This triggers the custom save method which generates the QR code
            created_count += 1
            print(f"  Added: {book.title}")
            
            if book.qr_code_image:
                print(f"    QR Code: {book.qr_code_image.name}")
            else:
                print("    WARNING: Failed to generate QR Code")
        else:
            # Update category for existing books
            existing = Book.objects.get(isbn=data['isbn'])
            if existing.category != data.get('category', 'GN'):
                existing.category = data.get('category', 'GN')
                existing.save(update_fields=['category'])
                print(f"  Updated category: {existing.title}")
            else:
                print(f"  Skipped: {data['title']}")
            
    print(f"\nSeed complete. Added {created_count} new books.")
    print(f"Total books in library: {Book.objects.count()}")

if __name__ == "__main__":
    seed_books()
