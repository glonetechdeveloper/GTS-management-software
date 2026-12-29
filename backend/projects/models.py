from django.conf import settings
from django.db import models


class TaskStatus(models.TextChoices):
    TODO = "To Do", "To Do"
    IN_PROGRESS = "In Progress", "In Progress"
    INTERNAL_REVIEW = "Internal Review", "Internal Review"
    CLIENT_REVIEW = "Client Review", "Client Review"
    APPROVED = "Approved", "Approved"
    COMPLETED = "Completed", "Completed"


class TaskPriority(models.TextChoices):
    LOW = "Low", "Low"
    MEDIUM = "Medium", "Medium"
    HIGH = "High", "High"
    URGENT = "Urgent", "Urgent"


class Task(models.Model):
    code = models.CharField(max_length=32, unique=True, blank=True)
    title = models.CharField(max_length=220)
    description = models.TextField(blank=True, default="")
    client_id = models.CharField(max_length=64, blank=True, default="")
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tasks",
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_tasks",
    )
    status = models.CharField(max_length=32, choices=TaskStatus.choices, default=TaskStatus.TODO)
    priority = models.CharField(max_length=16, choices=TaskPriority.choices, default=TaskPriority.MEDIUM)
    due_date = models.DateField(null=True, blank=True)
    internal_approved = models.BooleanField(default=False)
    revisions = models.PositiveIntegerField(default=0)
    hours_logged = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    handover_note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["due_date", "-id"]

    def _next_unique_code(self):
        num = max(407, 400 + (self.id or 0))
        while Task.objects.filter(code=f"TSK-{num}").exists():
            num += 1
        return f"TSK-{num}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.code:
            self.code = self._next_unique_code()
            Task.objects.filter(pk=self.pk).update(code=self.code)

    def __str__(self):
        return f"{self.code}: {self.title}"


class TaskSubtask(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="subtasks")
    label = models.CharField(max_length=220)
    done = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]


class TaskLink(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="links")
    label = models.CharField(max_length=120)
    url = models.URLField(max_length=400)

    class Meta:
        ordering = ["id"]


class TaskComment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="comments")
    author = models.CharField(max_length=150)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
