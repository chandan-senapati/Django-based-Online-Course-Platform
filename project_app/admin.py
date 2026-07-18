from django.contrib import admin
from .models import Course, Lesson, Question, Choice, Enrollment, Submission

# Define TabularInlines as requested
class ChoiceInline(admin.TabularInline):
    """
    Allows adding/editing Choices directly inside the Question admin panel.
    """
    model = Choice
    extra = 4


class QuestionInline(admin.TabularInline):
    """
    Allows adding/editing Questions directly inside the Lesson admin panel.
    """
    model = Question
    extra = 2


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """
    Admin configuration for Course model.
    """
    list_display = ('name', 'pub_date', 'total_enrollment')
    search_fields = ('name', 'description')
    list_filter = ('pub_date', 'instructors')
    filter_horizontal = ('instructors',)


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    """
    Admin configuration for Lesson model. Includes QuestionInline.
    """
    inlines = [QuestionInline]
    list_display = ('title', 'course', 'order')
    search_fields = ('title', 'content')
    list_filter = ('course',)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """
    Admin configuration for Question model. Includes ChoiceInline.
    """
    inlines = [ChoiceInline]
    list_display = ('question_text', 'lesson', 'grade')
    search_fields = ('question_text',)
    list_filter = ('lesson__course', 'lesson')


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    """
    Admin configuration for Choice model.
    """
    list_display = ('choice_text', 'question', 'is_correct')
    search_fields = ('choice_text',)
    list_filter = ('is_correct', 'question__lesson__course')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    """
    Admin configuration for Enrollment model.
    """
    list_display = ('user', 'course', 'date')
    search_fields = ('user__username', 'course__name')
    list_filter = ('date', 'course')


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    """
    Admin configuration for Submission model.
    """
    list_display = ('id', 'enrollment', 'score', 'created_at')
    search_fields = ('enrollment__user__username', 'enrollment__course__name')
    list_filter = ('created_at', 'enrollment__course')
    filter_horizontal = ('selected_choices',)
