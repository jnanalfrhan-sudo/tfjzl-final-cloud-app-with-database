from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.views import generic
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from .models import Course, Enrollment, Question, Choice, Submission
import logging

logger = logging.getLogger(__name__)


class CourseListView(generic.ListView):
    model = Course
    template_name = 'onlinecourse/course_list_bootstrap.html'


class CourseDetailView(generic.DetailView):
    model = Course
    template_name = 'onlinecourse/course_detail_bootstrap.html'


def extract_answers(request):
    submitted_anwsers = []

    for key in request.POST:
        if key.startswith('choice'):
            value = request.POST[key]
            choice_id = int(value)
            submitted_anwsers.append(choice_id)

    return submitted_anwsers


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    enrollment = get_object_or_404(
        Enrollment,
        user=request.user,
        course=course
    )

    submission = Submission.objects.create(
        enrollment=enrollment
    )

    selected_answers = extract_answers(request)

    for choice_id in selected_answers:
        choice = get_object_or_404(Choice, pk=choice_id)
        submission.choices.add(choice)

    return redirect(
        reverse(
            'onlinecourse:show_exam_result',
            args=(course.id, submission.id)
        )
    )


def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)

    submission = get_object_or_404(
        Submission,
        pk=submission_id,
        enrollment__user=request.user,
        enrollment__course=course
    )

    questions = Question.objects.filter(course=course)
    total_questions = questions.count()

    correct_answers = submission.choices.filter(
        is_correct=True
    ).count()

    grade = (
        correct_answers / total_questions * 100
        if total_questions > 0 else 0
    )

    context = {
        'course': course,
        'submission': submission,
        'questions': questions,
        'grade': grade,
        'selected_choices': submission.choices.all(),
    }

    return render(
        request,
        'onlinecourse/exam_result_bootstrap.html',
        context
    )