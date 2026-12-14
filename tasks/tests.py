from django.test import TestCase
from django.urls import reverse

from .models import Todo


class TodoCrudTests(TestCase):
    def setUp(self):
        self.a = Todo.objects.create(title="Buy groceries", description="Milk, bread, eggs")
        self.b = Todo.objects.create(title="Finish lab worksheet")  # no description

    # Activity 2
    def test_str_and_defaults(self):
        self.assertFalse(self.b.completed)
        self.assertEqual(self.b.description, "")
        self.assertIsNotNone(self.b.created_at)
        self.assertEqual(str(self.a), "Buy groceries (pending)")

    # Activity 3
    def test_list_and_detail(self):
        r = self.client.get(reverse("tasks:list"))
        self.assertContains(r, "Buy groceries")
        self.assertContains(r, "Pending")
        r = self.client.get(reverse("tasks:detail", args=[self.a.pk]))
        self.assertContains(r, "Milk, bread, eggs")

    def test_empty_list_message(self):
        Todo.objects.all().delete()
        self.assertContains(self.client.get(reverse("tasks:list")), "No tasks yet")

    def test_missing_task_returns_404(self):
        for name in ("tasks:detail", "tasks:update", "tasks:delete"):
            self.assertEqual(self.client.get(reverse(name, args=[9999])).status_code, 404)

    # Activity 4
    def test_create_get_shows_empty_form(self):
        r = self.client.get(reverse("tasks:create"))
        self.assertContains(r, "csrfmiddlewaretoken")
        self.assertContains(r, "Save")
        self.assertNotContains(r, "created_at")

    def test_create_valid(self):
        r = self.client.post(reverse("tasks:create"), {"title": "  Read chapter 5  ", "description": ""})
        task = Todo.objects.get(title="Read chapter 5")
        self.assertRedirects(r, reverse("tasks:detail", args=[task.pk]))

    def test_create_rejects_blank_whitespace_and_long_titles(self):
        for bad in ["", "     ", "x" * 151]:
            r = self.client.post(reverse("tasks:create"), {"title": bad, "description": "kept"})
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.context["form"].errors.get("title"))
            self.assertContains(r, "kept")  # entered values are redisplayed
        self.assertEqual(Todo.objects.count(), 2)

    def test_created_at_cannot_be_set_by_user(self):
        self.client.post(reverse("tasks:create"), {"title": "Hack", "created_at": "2000-01-01T00:00"})
        self.assertNotEqual(Todo.objects.get(title="Hack").created_at.year, 2000)

    # Activity 5
    def test_update_prepopulates_and_keeps_pk(self):
        url = reverse("tasks:update", args=[self.a.pk])
        self.assertContains(self.client.get(url), 'value="Buy groceries"')
        self.client.post(url, {"title": "Buy groceries today", "description": "Add rice"})
        self.a.refresh_from_db()
        self.assertEqual(self.a.title, "Buy groceries today")
        self.assertEqual(Todo.objects.count(), 2)

    def test_toggle_completed(self):
        url = reverse("tasks:update", args=[self.b.pk])
        self.client.post(url, {"title": self.b.title, "completed": "on"})
        self.b.refresh_from_db(); self.assertTrue(self.b.completed)
        self.client.post(url, {"title": self.b.title})  # unchecked box = False
        self.b.refresh_from_db(); self.assertFalse(self.b.completed)
        self.assertEqual(Todo.objects.count(), 2)

    # Activity 6
    def test_delete_get_does_not_delete(self):
        r = self.client.get(reverse("tasks:delete", args=[self.a.pk]))
        self.assertContains(r, "Buy groceries")
        self.assertContains(r, "csrfmiddlewaretoken")
        self.assertTrue(Todo.objects.filter(pk=self.a.pk).exists())

    def test_delete_post_removes_only_selected(self):
        r = self.client.post(reverse("tasks:delete", args=[self.a.pk]))
        self.assertRedirects(r, reverse("tasks:list"))
        self.assertFalse(Todo.objects.filter(pk=self.a.pk).exists())
        self.assertTrue(Todo.objects.filter(pk=self.b.pk).exists())
        self.assertEqual(self.client.get(reverse("tasks:detail", args=[self.a.pk])).status_code, 404)
