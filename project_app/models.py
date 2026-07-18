from django.db import models
from django.contrib.auth.models import User

class Course(models.Model):
    """
    Represents a course offered on the platform.
    """
    name = models.CharField(max_length=200, help_text="Enter the name of the course.")
    description = models.TextField(help_text="Provide a detailed description of the course.")
    pub_date = models.DateField(help_text="The date when the course is published.")
    image = models.ImageField(upload_to='course_images/', blank=True, null=True, help_text="Upload a cover image for the course.")
    total_enrollment = models.IntegerField(default=0, help_text="The total number of students enrolled.")
    instructors = models.ManyToManyField(User, related_name='instructed_courses', help_text="Select instructors for this course.")

    def __str__(self):
        return self.name


class Lesson(models.Model):
    """
    Represents a lesson content block belonging to a specific course.
    """
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons', help_text="The course this lesson belongs to.")
    title = models.CharField(max_length=200, help_text="Enter the title of the lesson.")
    order = models.IntegerField(help_text="The sequential order number of the lesson.")
    content = models.TextField(help_text="Write the body text/material for the lesson.")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.name} - {self.title}"


class Question(models.Model):
    """
    Represents a multiple-choice question inside a lesson.
    """
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='questions', help_text="The lesson this question belongs to.")
    question_text = models.CharField(max_length=500, help_text="Enter the question text.")
    grade = models.IntegerField(default=1, help_text="The grade/points awarded for a correct answer.")

    def __str__(self):
        return self.question_text


class Choice(models.Model):
    """
    Represents a single answer option for a multiple-choice question.
    """
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices', help_text="The question this choice belongs to.")
    choice_text = models.CharField(max_length=300, help_text="Enter the text of the choice.")
    is_correct = models.BooleanField(default=False, help_text="Check if this is the correct answer.")

    def __str__(self):
        return self.choice_text


class Enrollment(models.Model):
    """
    Represents a student's enrollment in a course.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    date = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'course') # Prevent duplicate enrollment

    def __str__(self):
        return f"{self.user.username} enrolled in {self.course.name}"


class Submission(models.Model):
    """
    Represents an exam submission containing user selected choices.
    """
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='submissions')
    selected_choices = models.ManyToManyField(Choice, help_text="Selected choices by the student.")
    score = models.IntegerField(default=0, help_text="The score obtained in the exam.")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Submission #{self.id} - {self.enrollment.user.username} - {self.enrollment.course.name} (Score: {self.score})"