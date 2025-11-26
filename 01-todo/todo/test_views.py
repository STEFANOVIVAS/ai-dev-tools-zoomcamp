from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from .models import Todo


class TodoListViewTest(TestCase):
    """Test cases for the todo list view."""
    
    def setUp(self):
        """Set up test client and sample todos."""
        self.client = Client()
        self.url = reverse('todo:todo_list')
        
        # Create sample todos
        self.todo1 = Todo.objects.create(
            title='Pending Todo',
            status='pending',
            priority='high'
        )
        self.todo2 = Todo.objects.create(
            title='In Progress Todo',
            status='in_progress',
            priority='medium'
        )
        self.todo3 = Todo.objects.create(
            title='Completed Todo',
            status='completed',
            priority='low'
        )
    
    def test_list_view_status_code(self):
        """Test that list view returns 200 status code."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
    
    def test_list_view_uses_correct_template(self):
        """Test that list view uses the correct template."""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todo/todo_list.html')
    
    def test_list_view_displays_all_todos(self):
        """Test that all todos are displayed in the list."""
        response = self.client.get(self.url)
        self.assertContains(response, 'Pending Todo')
        self.assertContains(response, 'In Progress Todo')
        self.assertContains(response, 'Completed Todo')
    
    def test_list_view_filter_by_pending(self):
        """Test filtering todos by pending status."""
        response = self.client.get(self.url + '?status=pending')
        self.assertContains(response, 'Pending Todo')
        self.assertNotContains(response, 'In Progress Todo')
        self.assertNotContains(response, 'Completed Todo')
    
    def test_list_view_filter_by_in_progress(self):
        """Test filtering todos by in_progress status."""
        response = self.client.get(self.url + '?status=in_progress')
        self.assertContains(response, 'In Progress Todo')
        self.assertNotContains(response, 'Pending Todo')
        self.assertNotContains(response, 'Completed Todo')
    
    def test_list_view_filter_by_completed(self):
        """Test filtering todos by completed status."""
        response = self.client.get(self.url + '?status=completed')
        self.assertContains(response, 'Completed Todo')
        self.assertNotContains(response, 'Pending Todo')
        self.assertNotContains(response, 'In Progress Todo')
    
    def test_list_view_empty_state(self):
        """Test list view when no todos exist."""
        Todo.objects.all().delete()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No todos yet')


class TodoCreateViewTest(TestCase):
    """Test cases for the todo create view."""
    
    def setUp(self):
        """Set up test client."""
        self.client = Client()
        self.url = reverse('todo:todo_create')
    
    def test_create_view_get_request(self):
        """Test GET request shows the form."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todo/todo_form.html')
        self.assertContains(response, 'Create New Todo')
    
    def test_create_view_post_valid_data(self):
        """Test POST with valid data creates todo and redirects."""
        form_data = {
            'title': 'New Test Todo',
            'description': 'Test description',
            'status': 'pending',
            'priority': 'high',
        }
        response = self.client.post(self.url, data=form_data)
        
        # Check redirect
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('todo:todo_list'))
        
        # Check todo was created
        self.assertTrue(Todo.objects.filter(title='New Test Todo').exists())
        todo = Todo.objects.get(title='New Test Todo')
        self.assertEqual(todo.description, 'Test description')
        self.assertEqual(todo.status, 'pending')
        self.assertEqual(todo.priority, 'high')
    
    def test_create_view_post_invalid_data(self):
        """Test POST with invalid data shows errors."""
        form_data = {
            'description': 'Missing title',
            'status': 'pending',
            'priority': 'medium',
        }
        response = self.client.post(self.url, data=form_data)
        
        # Should not redirect
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todo/todo_form.html')
        
        # Should not create todo
        self.assertEqual(Todo.objects.count(), 0)
    
    def test_create_view_success_message(self):
        """Test that success message is displayed after creation."""
        form_data = {
            'title': 'Success Message Test',
            'status': 'pending',
            'priority': 'medium',
        }
        response = self.client.post(self.url, data=form_data, follow=True)
        
        # Check for success message
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('created successfully', str(messages[0]))


class TodoEditViewTest(TestCase):
    """Test cases for the todo edit view."""
    
    def setUp(self):
        """Set up test client and sample todo."""
        self.client = Client()
        self.todo = Todo.objects.create(
            title='Original Title',
            description='Original description',
            status='pending',
            priority='medium'
        )
        self.url = reverse('todo:todo_edit', kwargs={'pk': self.todo.pk})
    
    def test_edit_view_get_request(self):
        """Test GET request shows form with existing data."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todo/todo_form.html')
        self.assertContains(response, 'Original Title')
        self.assertContains(response, 'Original description')
    
    def test_edit_view_post_valid_data(self):
        """Test POST with valid data updates todo."""
        form_data = {
            'title': 'Updated Title',
            'description': 'Updated description',
            'status': 'completed',
            'priority': 'high',
        }
        response = self.client.post(self.url, data=form_data)
        
        # Check redirect
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('todo:todo_list'))
        
        # Check todo was updated
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Updated Title')
        self.assertEqual(self.todo.description, 'Updated description')
        self.assertEqual(self.todo.status, 'completed')
        self.assertEqual(self.todo.priority, 'high')
    
    def test_edit_view_nonexistent_todo(self):
        """Test editing non-existent todo returns 404."""
        url = reverse('todo:todo_edit', kwargs={'pk': 9999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
    
    def test_edit_view_success_message(self):
        """Test that success message is displayed after update."""
        form_data = {
            'title': 'Updated Title',
            'status': 'pending',
            'priority': 'medium',
        }
        response = self.client.post(self.url, data=form_data, follow=True)
        
        # Check for success message
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('updated successfully', str(messages[0]))


class TodoDeleteViewTest(TestCase):
    """Test cases for the todo delete view."""
    
    def setUp(self):
        """Set up test client and sample todo."""
        self.client = Client()
        self.todo = Todo.objects.create(
            title='Todo to Delete',
            status='pending',
            priority='medium'
        )
        self.url = reverse('todo:todo_delete', kwargs={'pk': self.todo.pk})
    
    def test_delete_view_get_request(self):
        """Test GET request shows confirmation page."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'todo/todo_confirm_delete.html')
        self.assertContains(response, 'Todo to Delete')
        self.assertContains(response, 'Are you sure')
    
    def test_delete_view_post_request(self):
        """Test POST request deletes todo and redirects."""
        response = self.client.post(self.url)
        
        # Check redirect
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('todo:todo_list'))
        
        # Check todo was deleted
        self.assertFalse(Todo.objects.filter(pk=self.todo.pk).exists())
    
    def test_delete_view_nonexistent_todo(self):
        """Test deleting non-existent todo returns 404."""
        url = reverse('todo:todo_delete', kwargs={'pk': 9999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
    
    def test_delete_view_success_message(self):
        """Test that success message is displayed after deletion."""
        response = self.client.post(self.url, follow=True)
        
        # Check for success message
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('deleted successfully', str(messages[0]))


class TodoMarkResolvedViewTest(TestCase):
    """Test cases for the mark resolved view."""
    
    def setUp(self):
        """Set up test client and sample todo."""
        self.client = Client()
        self.todo = Todo.objects.create(
            title='Todo to Complete',
            status='pending',
            priority='medium'
        )
        self.url = reverse('todo:todo_mark_resolved', kwargs={'pk': self.todo.pk})
    
    def test_mark_resolved_post_request(self):
        """Test POST request marks todo as completed."""
        response = self.client.post(self.url)
        
        # Check redirect
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('todo:todo_list'))
        
        # Check todo was marked completed
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.status, 'completed')
        self.assertIsNotNone(self.todo.completed_at)
    
    def test_mark_resolved_sets_completed_timestamp(self):
        """Test that completed_at is set when marking resolved."""
        self.assertIsNone(self.todo.completed_at)
        
        self.client.post(self.url)
        
        self.todo.refresh_from_db()
        self.assertIsNotNone(self.todo.completed_at)
        self.assertIsInstance(self.todo.completed_at, timezone.datetime)
    
    def test_mark_resolved_nonexistent_todo(self):
        """Test marking non-existent todo returns 404."""
        url = reverse('todo:todo_mark_resolved', kwargs={'pk': 9999})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 404)
    
    def test_mark_resolved_success_message(self):
        """Test that success message is displayed."""
        response = self.client.post(self.url, follow=True)
        
        # Check for success message
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('marked as completed', str(messages[0]))
    
    def test_mark_resolved_get_request_redirects(self):
        """Test that GET request redirects without marking completed."""
        original_status = self.todo.status
        response = self.client.get(self.url)
        
        # Should redirect
        self.assertEqual(response.status_code, 302)
        
        # Should not change status
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.status, original_status)


class TodoURLTest(TestCase):
    """Test cases for URL reversing."""
    
    def test_todo_list_url_resolves(self):
        """Test that todo_list URL resolves correctly."""
        url = reverse('todo:todo_list')
        self.assertEqual(url, '/todos/')
    
    def test_todo_create_url_resolves(self):
        """Test that todo_create URL resolves correctly."""
        url = reverse('todo:todo_create')
        self.assertEqual(url, '/todos/create/')
    
    def test_todo_edit_url_resolves(self):
        """Test that todo_edit URL resolves correctly."""
        url = reverse('todo:todo_edit', kwargs={'pk': 1})
        self.assertEqual(url, '/todos/1/edit/')
    
    def test_todo_delete_url_resolves(self):
        """Test that todo_delete URL resolves correctly."""
        url = reverse('todo:todo_delete', kwargs={'pk': 1})
        self.assertEqual(url, '/todos/1/delete/')
    
    def test_todo_mark_resolved_url_resolves(self):
        """Test that todo_mark_resolved URL resolves correctly."""
        url = reverse('todo:todo_mark_resolved', kwargs={'pk': 1})
        self.assertEqual(url, '/todos/1/resolve/')


class TodoIntegrationTest(TestCase):
    """Integration tests for complete todo workflow."""
    
    def setUp(self):
        """Set up test client."""
        self.client = Client()
    
    def test_complete_todo_workflow(self):
        """Test the complete workflow: create -> edit -> mark resolved -> delete."""
        
        # 1. Create a todo
        create_url = reverse('todo:todo_create')
        create_data = {
            'title': 'Integration Test Todo',
            'description': 'Testing workflow',
            'status': 'pending',
            'priority': 'high',
        }
        response = self.client.post(create_url, data=create_data)
        self.assertEqual(response.status_code, 302)
        
        # Verify todo exists
        todo = Todo.objects.get(title='Integration Test Todo')
        self.assertEqual(todo.status, 'pending')
        
        # 2. Edit the todo
        edit_url = reverse('todo:todo_edit', kwargs={'pk': todo.pk})
        edit_data = {
            'title': 'Updated Integration Test',
            'description': 'Updated description',
            'status': 'in_progress',
            'priority': 'medium',
        }
        response = self.client.post(edit_url, data=edit_data)
        self.assertEqual(response.status_code, 302)
        
        todo.refresh_from_db()
        self.assertEqual(todo.title, 'Updated Integration Test')
        self.assertEqual(todo.status, 'in_progress')
        
        # 3. Mark as resolved
        resolve_url = reverse('todo:todo_mark_resolved', kwargs={'pk': todo.pk})
        response = self.client.post(resolve_url)
        self.assertEqual(response.status_code, 302)
        
        todo.refresh_from_db()
        self.assertEqual(todo.status, 'completed')
        self.assertIsNotNone(todo.completed_at)
        
        # 4. Delete the todo
        delete_url = reverse('todo:todo_delete', kwargs={'pk': todo.pk})
        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 302)
        
        # Verify todo is deleted
        self.assertFalse(Todo.objects.filter(pk=todo.pk).exists())
    
    def test_todo_with_due_date_workflow(self):
        """Test creating and managing a todo with a due date."""
        future_date = timezone.now() + timedelta(days=7)
        
        # Create todo with due date
        create_url = reverse('todo:todo_create')
        create_data = {
            'title': 'Todo with Due Date',
            'status': 'pending',
            'priority': 'high',
            'due_date': future_date.strftime('%Y-%m-%dT%H:%M'),
        }
        response = self.client.post(create_url, data=create_data)
        self.assertEqual(response.status_code, 302)
        
        # Verify due date was saved
        todo = Todo.objects.get(title='Todo with Due Date')
        self.assertIsNotNone(todo.due_date)
