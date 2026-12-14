from django.conf import settings
from django.db import models
from django.utils import timezone

class Task(models.Model):
    class Priority(models.TextChoices):
        LOW = "low", "Низкий"
        NORMAL = "normal", "Обычный"
        HIGH = "high", "Высокий"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    date_added = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField("Срок выполнения", null=True, blank=True)
    priority = models.CharField("Приоритет", max_length=6, choices=Priority.choices, default=Priority.NORMAL)
    completed = models.BooleanField("Выполнена", default=False)

    def __str__(self):
        return self.title

    @property
    def overdue(self):
        return not self.completed and self.due_date is not None and self.due_date < timezone.now()
