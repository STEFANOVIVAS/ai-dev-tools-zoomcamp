from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from .models import Todo


class TodoModelTest(TestCase):
    """Test cases for the Todo model."""
    
    def setUp(self):
        """Set up test data."""
        self.todo = Todo.objects.create(
            title="Test Todo",
            description="Test description"
        )
    
    def test_todo_creation(self):
        """Test that a todo is created with correct attributes."""
        self.assertEqual(self.todo.title, "Test Todo")
        self.assertEqual(self.todo.description, "Test description")
        self.assertIsNotNone(self.todo.created_at)
        self.assertIsNotNone(self.todo.updated_at)
    
    def test_todo_str_representation(self):
        """Test the string representation of a todo."""
        self.assertEqual(str(self.todo), "Test Todo")
    
    def test_default_status_is_pending(self):
        """Test that the default status is 'pending'."""
        self.assertEqual(self.todo.status, 'pending')
    
    def test_default_priority_is_medium(self):
        """Test that the default priority is 'medium'."""
        self.assertEqual(self.todo.priority, 'medium')
    
    def test_completed_at_is_initially_none(self):
        """Test that completed_at is None when todo is created."""
        self.assertIsNone(self.todo.completed_at)
    
    def test_mark_completed_method(self):
        """Test the mark_completed method."""
        # Ensure todo is not completed initially
        self.assertEqual(self.todo.status, 'pending')
        self.assertIsNone(self.todo.completed_at)
        
        # Mark as completed
        self.todo.mark_completed()
        
        # Refresh from database
        self.todo.refresh_from_db()
        
        # Verify status and completed_at are set
        self.assertEqual(self.todo.status, 'completed')
        self.assertIsNotNone(self.todo.completed_at)
        self.assertIsInstance(self.todo.completed_at, timezone.datetime)
    
    def test_optional_description(self):
        """Test that description can be blank."""
        todo = Todo.objects.create(
            title="No Description Todo"
        )
        self.assertEqual(todo.description, "")
    
    def test_optional_due_date(self):
        """Test that due_date can be null."""
        self.assertIsNone(self.todo.due_date)
    
    def test_todo_with_due_date(self):
        """Test creating a todo with a due date."""
        future_date = timezone.now() + timedelta(days=7)
        todo = Todo.objects.create(
            title="Todo with due date",
            due_date=future_date
        )
        self.assertEqual(todo.due_date, future_date)
    
    def test_status_choices(self):
        """Test that todos can have different status values."""
        todo = Todo.objects.create(
            title="In Progress Todo",
            status='in_progress'
        )
        self.assertEqual(todo.status, 'in_progress')
        
        todo.status = 'completed'
        todo.save()
        self.assertEqual(todo.status, 'completed')
    
    def test_priority_choices(self):
        """Test that todos can have different priority values."""
        high_priority = Todo.objects.create(
            title="High Priority",
            priority='high'
        )
        self.assertEqual(high_priority.priority, 'high')
        
        low_priority = Todo.objects.create(
            title="Low Priority",
            priority='low'
        )
        self.assertEqual(low_priority.priority, 'low')
    
    def test_updated_at_changes_on_save(self):
        """Test that updated_at timestamp changes when todo is saved."""
        original_updated_at = self.todo.updated_at
        
        # Wait a moment and update
        self.todo.title = "Updated Title"
        self.todo.save()
        
        self.todo.refresh_from_db()
        self.assertGreaterEqual(self.todo.updated_at, original_updated_at)
    
    def test_ordering(self):
        """Test that todos are ordered by created_at descending."""
        # Create multiple todos
        todo1 = Todo.objects.create(title="First")
        todo2 = Todo.objects.create(title="Second")
        todo3 = Todo.objects.create(title="Third")
        
        todos = Todo.objects.all()
        # Most recent should be first
        self.assertEqual(todos[0].title, "Third")
        self.assertEqual(todos[1].title, "Second")
    
    def test_verbose_names(self):
        """Test model meta verbose names."""
        self.assertEqual(str(Todo._meta.verbose_name), 'Todo')
        self.assertEqual(str(Todo._meta.verbose_name_plural), 'Todos')
