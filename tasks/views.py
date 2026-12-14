from django.shortcuts import get_object_or_404, redirect, render

from .forms import TodoForm
from .models import Todo


def task_list(request):
    tasks = Todo.objects.all()  # uses Meta.ordering
    return render(request, "tasks/task_list.html", {"tasks": tasks})


def task_detail(request, pk):
    task = get_object_or_404(Todo, pk=pk)
    return render(request, "tasks/task_detail.html", {"task": task})


def task_create(request):
    if request.method == "POST":
        form = TodoForm(request.POST)
        if form.is_valid():
            task = form.save()
            return redirect("tasks:detail", pk=task.pk)
    else:
        form = TodoForm()
    return render(request, "tasks/task_form.html", {"form": form, "is_edit": False})


def task_update(request, pk):
    task = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        form = TodoForm(request.POST, instance=task)  # bound to the same record
        if form.is_valid():
            form.save()
            return redirect("tasks:detail", pk=task.pk)
    else:
        form = TodoForm(instance=task)
    return render(
        request, "tasks/task_form.html", {"form": form, "task": task, "is_edit": True}
    )


def task_delete(request, pk):
    task = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        task.delete()
        return redirect("tasks:list")
    # GET only shows the confirmation page; nothing is deleted.
    return render(request, "tasks/task_confirm_delete.html", {"task": task})
