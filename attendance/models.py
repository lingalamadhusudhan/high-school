from django.conf import settings
from django.db import models
from students.models import Student


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = 'present', 'Present'
        ABSENT = 'absent', 'Absent'
        LATE = 'late', 'Late'

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='attendance_records',
    )
    date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PRESENT,
    )
    id_card_disabled = models.BooleanField(default=False)
    remarks = models.CharField(max_length=255, blank=True)
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='marked_attendance',
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'date'],
                name='unique_student_attendance_per_day',
            )
        ]
        ordering = ['-date', 'student__roll_number']

    def save(self, *args, **kwargs):
        # Automatically disable same-day campus ID card access when marked absent
        self.id_card_disabled = self.status == self.Status.ABSENT
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student} - {self.date} ({self.get_status_display()})"