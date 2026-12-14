from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Task

class TaskTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.first = user.objects.create_user(username="first")
        cls.second = user.objects.create_user(username="second")
        cls.mine = Task.objects.create(owner=cls.first, title="Первая задача")
        cls.foreign = Task.objects.create(owner=cls.second, title="Чужая задача")

    def login(self):
        self.client.force_login(self.first)

    def test_guest_redirect(self):
        self.assertRedirects(self.client.get("/tasks/"), "/users/login/?next=/tasks/")

    def test_only_own_list(self):
        self.login()
        response = self.client.get("/tasks/")
        self.assertContains(response, self.mine.title)
        self.assertNotContains(response, self.foreign.title)

    def test_create_owner(self):
        self.login()
        self.assertRedirects(self.client.post(reverse("task-new"), {
            "title": "Новая", "priority": "high", "owner": self.second.pk,
        }), "/tasks/")
        self.assertEqual(Task.objects.get(title="Новая").owner, self.first)

    def test_invalid_date(self):
        self.login()
        response = self.client.post(reverse("task-new"), {
            "title": "Новая", "priority": "normal", "due_date": "bad",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("due_date", response.context["form"].errors)
        self.assertFalse(Task.objects.filter(title="Новая").exists())

    def test_owner_edit(self):
        self.login()
        self.assertRedirects(self.client.post(reverse("task-edit", args=[self.mine.pk]), {
            "title": "Обновление", "priority": "high", "due_date": "2027-01-05T10:00",
        }), "/tasks/")
        self.mine.refresh_from_db()
        self.assertEqual(self.mine.priority, "high")
        self.assertIsNotNone(self.mine.due_date)

    def test_foreign_edit_delete_toggle(self):
        self.login()
        for name in ("task-edit", "task-delete", "task-toggle"):
            self.assertEqual(self.client.post(reverse(name, args=[self.foreign.pk])).status_code, 404)
        self.foreign.refresh_from_db()
        self.assertFalse(self.foreign.completed)

    def test_missing_id(self):
        self.login()
        self.assertEqual(self.client.get(reverse("task-edit", args=[10000])).status_code, 404)

    def test_toggle_only_post(self):
        self.login()
        url = reverse("task-toggle", args=[self.mine.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        for expected in (True, False):
            self.assertRedirects(self.client.post(url), "/tasks/")
            self.mine.refresh_from_db()
            self.assertEqual(self.mine.completed, expected)

    def test_delete_confirmation_and_post(self):
        self.login()
        url = reverse("task-delete", args=[self.mine.pk])
        self.assertContains(self.client.get(url), "Удалить задачу?")
        self.assertTrue(Task.objects.filter(pk=self.mine.pk).exists())
        self.assertRedirects(self.client.post(url), "/tasks/")
        self.assertFalse(Task.objects.filter(pk=self.mine.pk).exists())

    def test_registration_and_post_logout(self):
        password = "Local-demo-only!0924"
        self.assertRedirects(self.client.post(reverse("register"), {
            "username": "registered", "password1": password, "password2": password,
        }), "/tasks/")
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)
        self.assertRedirects(self.client.post(reverse("logout")), "/")
        self.assertNotIn("_auth_user_id", self.client.session)
