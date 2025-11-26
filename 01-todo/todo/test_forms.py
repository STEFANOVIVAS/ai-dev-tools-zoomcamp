from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from .forms import TodoForm
from .models import Todo


class TodoFormTest(TestCase):
    """Test cases for the TodoForm."""
    
    def test_form_with_valid_data(self):
        """Test form is valid with all required fields."""
        form_data = {
            'title': 'Test Todo',
            'description': 'Test description',
            'status': 'pending',
            'priority': 'medium',
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_missing_title(self):
        """Test form is invalid without title."""
        form_data = {
            'description': 'Test description',
            'status': 'pending',
            'priority': 'medium',
        }
        form = TodoForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)
    
    def test_form_with_minimal_data(self):
        """Test form is valid with only required fields."""
        form_data = {
            'title': 'Minimal Todo',
            'status': 'pending',
            'priority': 'medium',
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_without_description(self):
        """Test form is valid without description (optional field)."""
        form_data = {
            'title': 'No Description',
            'status': 'pending',
            'priority': 'high',
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_without_due_date(self):
        """Test form is valid without due_date (optional field)."""
        form_data = {
            'title': 'No Due Date',
            'status': 'pending',
            'priority': 'low',
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_with_due_date(self):
        """Test form accepts valid due_date."""
        future_date = timezone.now() + timedelta(days=7)
        form_data = {
            'title': 'Todo with due date',
            'status': 'pending',
            'priority': 'medium',
            'due_date': future_date.strftime('%Y-%m-%dT%H:%M'),
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_invalid_status(self):
        """Test form rejects invalid status choices."""
        form_data = {
            'title': 'Invalid Status',
            'status': 'invalid_status',
            'priority': 'medium',
        }
        form = TodoForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('status', form.errors)
    
    def test_form_invalid_priority(self):
        """Test form rejects invalid priority choices."""
        form_data = {
            'title': 'Invalid Priority',
            'status': 'pending',
            'priority': 'invalid_priority',
        }
        form = TodoForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('priority', form.errors)
    
    def test_form_valid_status_choices(self):
        """Test form accepts all valid status choices."""
        valid_statuses = ['pending', 'in_progress', 'completed']
        
        for status in valid_statuses:
            form_data = {
                'title': f'Todo with {status} status',
                'status': status,
                'priority': 'medium',
            }
            form = TodoForm(data=form_data)
            self.assertTrue(form.is_valid(), f"Form should be valid with status={status}")
    
    def test_form_valid_priority_choices(self):
        """Test form accepts all valid priority choices."""
        valid_priorities = ['low', 'medium', 'high']
        
        for priority in valid_priorities:
            form_data = {
                'title': f'Todo with {priority} priority',
                'status': 'pending',
                'priority': priority,
            }
            form = TodoForm(data=form_data)
            self.assertTrue(form.is_valid(), f"Form should be valid with priority={priority}")
    
    def test_form_saves_correctly(self):
        """Test that form saves data correctly to database."""
        form_data = {
            'title': 'Save Test Todo',
            'description': 'Save test description',
            'status': 'in_progress',
            'priority': 'high',
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
        
        todo = form.save()
        self.assertEqual(todo.title, 'Save Test Todo')
        self.assertEqual(todo.description, 'Save test description')
        self.assertEqual(todo.status, 'in_progress')
        self.assertEqual(todo.priority, 'high')
    
    def test_form_update_existing_todo(self):
        """Test that form can update an existing todo."""
        # Create a todo
        todo = Todo.objects.create(
            title='Original Title',
            status='pending',
            priority='low'
        )
        
        # Update via form
        form_data = {
            'title': 'Updated Title',
            'description': 'New description',
            'status': 'completed',
            'priority': 'high',
        }
        form = TodoForm(data=form_data, instance=todo)
        self.assertTrue(form.is_valid())
        
        updated_todo = form.save()
        self.assertEqual(updated_todo.id, todo.id)
        self.assertEqual(updated_todo.title, 'Updated Title')
        self.assertEqual(updated_todo.description, 'New description')
        self.assertEqual(updated_todo.status, 'completed')
        self.assertEqual(updated_todo.priority, 'high')
    
    def test_form_fields_have_widgets(self):
        """Test that form fields have proper widgets with CSS classes."""
        form = TodoForm()
        
        # Check that widgets have form-control class
        self.assertIn('form-control', form.fields['title'].widget.attrs.get('class', ''))
        self.assertIn('form-control', form.fields['description'].widget.attrs.get('class', ''))
        self.assertIn('form-control', form.fields['status'].widget.attrs.get('class', ''))
        self.assertIn('form-control', form.fields['priority'].widget.attrs.get('class', ''))
    
    def test_form_title_max_length(self):
        """Test form validates title max length."""
        long_title = 'x' * 201  # Exceeds max_length of 200
        form_data = {
            'title': long_title,
            'status': 'pending',
            'priority': 'medium',
        }
        form = TodoForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('title', form.errors)
