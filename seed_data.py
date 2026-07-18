import os
import django
from datetime import date

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'final_Project.settings')
django.setup()

from django.contrib.auth.models import User
from project_app.models import Course, Lesson, Question, Choice

def seed():
    print("Seeding database...")
    
    # 1. Create Superuser / Admin
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@example.com',
            'is_staff': True,
            'is_superuser': True
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
        print("Superuser created: username='admin', password='admin123'")
    else:
        print("Superuser 'admin' already exists.")

    # 2. Create Instructor
    instructor, created = User.objects.get_or_create(
        username='prof_alex',
        defaults={
            'email': 'alex@example.com',
            'is_staff': True
        }
    )
    if created:
        instructor.set_password('instructor123')
        instructor.save()
        print("Instructor created: username='prof_alex', password='instructor123'")

    # 3. Create Sample Course
    course, created = Course.objects.get_or_create(
        name='Mastering Bootstrap 5 & Django integration',
        defaults={
            'description': 'Learn how to build premium, modern web applications combining the power of Django on the backend with responsive, eye-catching Bootstrap 5 templates on the frontend.',
            'pub_date': date.today(),
            'total_enrollment': 0
        }
    )
    if created:
        course.instructors.add(admin_user, instructor)
        print(f"Course '{course.name}' created.")
    else:
        print(f"Course '{course.name}' already exists.")

    # 4. Create Lessons
    l1, created = Lesson.objects.get_or_create(
        course=course,
        title='Introduction to Bootstrap 5 Grid System',
        defaults={
            'order': 1,
            'content': 'The Bootstrap 5 grid system uses a series of containers, rows, and columns to layout and align content. It is built with flexbox and is fully responsive. \n\n1. Containers (.container or .container-fluid) provide a means to center and horizontally pad your site\'s contents.\n2. Rows (.row) are wrappers for columns. Each row has 12 virtual grid units.\n3. Columns (.col) are incredibly flexible. You can specify sizing using classes like .col-md-6 to span half the grid on medium screens and up.'
        }
    )
    if created:
        print(f"Lesson '{l1.title}' created.")

    l2, created = Lesson.objects.get_or_create(
        course=course,
        title='Django Function-Based Views (FBV) and CSRF',
        defaults={
            'order': 2,
            'content': 'Function-based views are simple Python functions that receive an HttpRequest object and return an HttpResponse object.\n\nTo accept forms securely, Django uses CSRF (Cross-Site Request Forgery) protection. Always include the {% csrf_token %} tag inside POST forms. Django checks this token on submission to prevent unauthorized actions.'
        }
    )
    if created:
        print(f"Lesson '{l2.title}' created.")

    # 5. Create Questions
    q1, created = Question.objects.get_or_create(
        lesson=l1,
        question_text='How many virtual column columns/units are inside a single Bootstrap 5 row?',
        defaults={'grade': 5}
    )
    if created:
        Choice.objects.get_or_create(question=q1, choice_text='6 units', is_correct=False)
        Choice.objects.get_or_create(question=q1, choice_text='10 units', is_correct=False)
        Choice.objects.get_or_create(question=q1, choice_text='12 units', is_correct=True)
        Choice.objects.get_or_create(question=q1, choice_text='16 units', is_correct=False)
        print(f"Question 1 and choices created.")

    q2, created = Question.objects.get_or_create(
        lesson=l2,
        question_text='What Django template tag is required inside forms that make POST requests?',
        defaults={'grade': 5}
    )
    if created:
        Choice.objects.get_or_create(question=q2, choice_text='{% load static %}', is_correct=False)
        Choice.objects.get_or_create(question=q2, choice_text='{% csrf_token %}', is_correct=True)
        Choice.objects.get_or_create(question=q2, choice_text='{% csrf_safe %}', is_correct=False)
        Choice.objects.get_or_create(question=q2, choice_text='{% form_token %}', is_correct=False)
        print(f"Question 2 and choices created.")

    print("Seeding completed successfully!")

if __name__ == '__main__':
    seed()
