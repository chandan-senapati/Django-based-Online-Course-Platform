from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.urls import reverse
from django.http import Http404

from .models import Course, Lesson, Question, Choice, Enrollment, Submission
from .forms import RegisterForm

def index(request):
    """
    Renders the homepage of the Online Course Platform, showing featured courses.
    """
    featured_courses = Course.objects.all().order_by('-pub_date')[:3]
    return render(request, 'index.html', {'featured_courses': featured_courses})


def course_list(request):
    """
    Renders a list of all courses available on the platform.
    """
    courses = Course.objects.all().order_by('name')
    return render(request, 'course_list.html', {'courses': courses})


def course_detail(request, id):
    """
    Renders the details of a specific course.
    If the student is enrolled, they can see lessons and the exam.
    Supports two templates: course_detail.html and course_details_bootstrap.html
    (accessible via query param ?layout=bootstrap or default).
    """
    course = get_object_or_404(Course, id=id)
    
    # Check if the user is enrolled
    is_enrolled = False
    submission = None
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
        if enrollment:
            is_enrolled = True
            # Check if user has already submitted the exam
            submission = Submission.objects.filter(enrollment=enrollment).order_by('-created_at').first()

    # Get lessons ordered by order
    lessons = course.lessons.all().order_by('order')
    
    # Gather questions for the exam
    questions = Question.objects.filter(lesson__in=lessons).prefetch_related('choices')
    total_possible_score = sum(q.grade for q in questions)

    context = {
        'course': course,
        'lessons': lessons,
        'questions': questions,
        'is_enrolled': is_enrolled,
        'submission': submission,
        'total_possible_score': total_possible_score,
    }
    
    # Use layout parameter to toggle template styling
    layout = request.GET.get('layout', 'default')
    if layout == 'bootstrap':
        return render(request, 'course_details_bootstrap.html', context)
    return render(request, 'course_detail.html', context)


@login_required
def enroll(request):
    """
    Handles user enrollment in a course. Prevents duplicate enrollments.
    """
    if request.method == "POST":
        course_id = request.POST.get("course_id")
        course = get_object_or_404(Course, id=course_id)
        
        # Prevent duplicate enrollment
        enrollment, created = Enrollment.objects.get_or_create(user=request.user, course=course)
        
        if created:
            course.total_enrollment += 1
            course.save()
            messages.success(request, f"Successfully enrolled in {course.name}!")
        else:
            messages.warning(request, f"You are already enrolled in {course.name}.")
            
        return redirect('course_detail', id=course.id)
        
    return redirect('course_list')


@login_required
def submit(request):
    """
    Handles exam submission logic:
    1. Reads selected answers.
    2. Compares selected choices with correct choices.
    3. Calculates score based on question grades.
    4. Saves Submission.
    5. Redirects to Result page.
    """
    if request.method == "POST":
        course_id = request.POST.get("course_id")
        course = get_object_or_404(Course, id=course_id)
        
        # Ensure user is enrolled
        enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
        if not enrollment:
            messages.error(request, "You must be enrolled to submit an exam.")
            return redirect('course_detail', id=course.id)
            
        # Prevent multiple submissions (if user already submitted and we want to lock it)
        existing_submission = Submission.objects.filter(enrollment=enrollment).first()
        if existing_submission:
            messages.warning(request, "You have already completed the exam for this course.")
            request.session['last_submission_id'] = existing_submission.id
            return redirect('show_exam_result')

        # Retrieve questions to validate and calculate scores
        lessons = course.lessons.all()
        questions = Question.objects.filter(lesson__in=lessons)
        
        if not questions.exists():
            messages.error(request, "This course does not have any exam questions.")
            return redirect('course_detail', id=course.id)

        # Validate empty submission
        answered_any = False
        selected_choice_ids = []
        for question in questions:
            choice_id = request.POST.get(f"question_{question.id}")
            if choice_id:
                answered_any = True
                selected_choice_ids.append(int(choice_id))

        if not answered_any:
            messages.error(request, "Submission failed: You must answer at least one question.")
            return redirect('course_detail', id=course.id)

        # Retrieve selected Choice objects
        selected_choices = Choice.objects.filter(id__in=selected_choice_ids)

        # Calculate score (sum up grade points for correct choices)
        score = 0
        for choice in selected_choices:
            if choice.is_correct:
                score += choice.question.grade

        # Create Submission
        submission = Submission.objects.create(
            enrollment=enrollment,
            score=score
        )
        submission.selected_choices.set(selected_choices)
        
        # Store in session to pass to the result view
        request.session['last_submission_id'] = submission.id
        
        messages.success(request, "Exam submitted successfully!")
        return redirect('show_exam_result')
        
    return redirect('course_list')


@login_required
def show_exam_result(request):
    """
    Renders the result page for the exam submission:
    Displays score, percentage, correct/wrong counts, and question-wise analysis.
    """
    submission_id = request.session.get('last_submission_id')
    if not submission_id:
        messages.warning(request, "No recent exam submission found.")
        return redirect('course_list')
        
    submission = get_object_or_404(Submission, id=submission_id)
    enrollment = submission.enrollment
    course = enrollment.course
    
    # Calculate questions data
    lessons = course.lessons.all()
    questions = Question.objects.filter(lesson__in=lessons)
    
    # Build list of chosen answers
    selected_choices = submission.selected_choices.all()
    selected_choices_map = {choice.question_id: choice for choice in selected_choices}
    
    analysis = []
    correct_count = 0
    wrong_count = 0
    total_possible_score = sum(q.grade for q in questions)
    
    for q in questions:
        selected_choice = selected_choices_map.get(q.id)
        correct_choices = q.choices.filter(is_correct=True)
        # Assuming single correct choice per question for simplicity, but handle multiple just in case
        correct_choice = correct_choices.first()
        
        is_correct = False
        if selected_choice and selected_choice.is_correct:
            is_correct = True
            correct_count += 1
        else:
            wrong_count += 1
            
        analysis.append({
            'question': q,
            'selected_choice': selected_choice,
            'correct_choice': correct_choice,
            'is_correct': is_correct,
        })
        
    percentage = (submission.score / total_possible_score * 100) if total_possible_score > 0 else 0
    is_passed = percentage >= 50.0  # Pass threshold is 50%
    
    context = {
        'submission': submission,
        'course': course,
        'analysis': analysis,
        'correct_count': correct_count,
        'wrong_count': wrong_count,
        'total_questions': questions.count(),
        'total_possible_score': total_possible_score,
        'percentage': percentage,
        'is_passed': is_passed,
    }
    return render(request, 'result.html', context)


def register_request(request):
    """
    Handles user registration request.
    """
    if request.user.is_authenticated:
        return redirect('index')
        
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Registration successful. Welcome, {user.username}!")
            return redirect('index')
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'register_form': form})


def login_request(request):
    """
    Handles user login request.
    """
    if request.user.is_authenticated:
        return redirect('index')
        
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Logged in successfully. Welcome back, {username}!")
                return redirect('index')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'login_form': form})


def logout_request(request):
    """
    Handles logging out the user.
    """
    logout(request)
    messages.info(request, "You have logged out successfully.")
    return redirect('index')
