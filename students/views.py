from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Student
from .forms import StudentForm
import requests

# Create your views here.

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger


def student_list(request):
    query = request.GET.get('q', '')
    students = Student.objects.all()
    if query:
        students = students.filter(
            models.Q(first_name__icontains=query) | models.Q(last_name__icontains=query) | models.Q(email__icontains=query)
        )
    # pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(students.order_by('last_name', 'first_name'), 10)
    try:
        students_page = paginator.page(page)
    except PageNotAnInteger:
        students_page = paginator.page(1)
    except EmptyPage:
        students_page = paginator.page(paginator.num_pages)
    return render(request, 'students/student_list.html', {'students': students_page, 'query': query})


def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('student_list')
    else:
        form = StudentForm()
    return render(request, 'students/student_form.html', {'form': form})


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    return render(request, 'students/student_form.html', {'form': form})


def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        return redirect('student_list')
    return render(request, 'students/student_confirm_delete.html', {'student': student})


def projects(request):
    username = request.GET.get('username', 'Tamilvanan005')
    url = f'https://api.github.com/users/{username}/repos?per_page=100&sort=updated'
    repos = []
    error = None
    try:
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            repos = resp.json()
        elif resp.status_code == 404:
            error = 'GitHub user not found.'
        else:
            error = f'GitHub API error (status {resp.status_code}).'
    except requests.RequestException as e:
        error = f'Error fetching from GitHub: {e}'

    return render(request, 'students/projects.html', {'repos': repos, 'username': username, 'error': error})