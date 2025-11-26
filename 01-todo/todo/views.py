from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.urls import reverse
from .models import Todo
from .forms import TodoForm


def todo_list(request):
    """Display list of all todos."""
    todos = Todo.objects.all()
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        todos = todos.filter(status=status_filter)
    
    context = {
        'todos': todos,
        'status_filter': status_filter,
    }
    return render(request, 'todo/todo_list.html', context)


def todo_create(request):
    """Create a new todo."""
    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            todo = form.save()
            messages.success(request, f'Todo "{todo.title}" created successfully!')
            return redirect('todo:todo_list')
    else:
        form = TodoForm()
    
    return render(request, 'todo/todo_form.html', {
        'form': form,
        'title': 'Create New Todo'
    })


def todo_edit(request, pk):
    """Edit an existing todo."""
    todo = get_object_or_404(Todo, pk=pk)
    
    if request.method == 'POST':
        form = TodoForm(request.POST, instance=todo)
        if form.is_valid():
            todo = form.save()
            messages.success(request, f'Todo "{todo.title}" updated successfully!')
            return redirect('todo:todo_list')
    else:
        form = TodoForm(instance=todo)
    
    return render(request, 'todo/todo_form.html', {
        'form': form,
        'title': 'Edit Todo',
        'todo': todo
    })


def todo_delete(request, pk):
    """Delete a todo."""
    todo = get_object_or_404(Todo, pk=pk)
    
    if request.method == 'POST':
        title = todo.title
        todo.delete()
        messages.success(request, f'Todo "{title}" deleted successfully!')
        return redirect('todo:todo_list')
    
    return render(request, 'todo/todo_confirm_delete.html', {'todo': todo})


def todo_mark_resolved(request, pk):
    """Mark a todo as completed/resolved."""
    todo = get_object_or_404(Todo, pk=pk)
    
    if request.method == 'POST':
        todo.mark_completed()
        messages.success(request, f'Todo "{todo.title}" marked as completed!')
        return redirect('todo:todo_list')
    
    return redirect('todo:todo_list')
