from django.contrib.auth.decorators import login_required
from django.db.models import Case, F, IntegerField, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST
from .forms import TaskForm
from .models import Task

@login_required
def task_list(request):
    tasks = Task.objects.filter(owner=request.user).annotate(priority_rank=Case(
        When(priority=Task.Priority.HIGH, then=Value(0)),
        When(priority=Task.Priority.NORMAL, then=Value(1)), default=Value(2),
        output_field=IntegerField(),
    )).order_by("completed", "priority_rank", F("due_date").asc(nulls_last=True), "-date_added", "pk")
    return render(request, "task_list.html", {"tasks": tasks})

@login_required
@require_http_methods(["GET", "POST"])
def task_form(request, task_id=None):
    task = get_object_or_404(Task, pk=task_id, owner=request.user) if task_id is not None else None
    form = TaskForm(request.POST if request.method == "POST" else None, instance=task)
    if request.method == "POST" and form.is_valid():
        saved = form.save(commit=False)
        saved.owner = request.user
        saved.save()
        return redirect("task-list")
    return render(request, "task_form.html", {"form": form, "task": task})

@login_required
@require_http_methods(["GET", "POST"])
def task_delete(request, task_id):
    task = get_object_or_404(Task, pk=task_id, owner=request.user)
    if request.method == "POST":
        task.delete()
        return redirect("task-list")
    return render(request, "task_delete.html", {"task": task})

@login_required
@require_POST
def task_toggle(request, task_id):
    task = get_object_or_404(Task, pk=task_id, owner=request.user)
    task.completed = not task.completed
    task.save(update_fields=["completed"])
    return redirect("task-list")
