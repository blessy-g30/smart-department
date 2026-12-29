from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    ROLES = [('admin', 'HOD'), ('staff', 'Staff'), ('student', 'Student')]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLES)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    reg_no = models.CharField(max_length=20, unique=True)
    year = models.IntegerField(default=1)
    phone = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    dob = models.DateField(null=True, blank=True)
    blood_group = models.CharField(max_length=5, blank=True)
    district = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)
    parent_name = models.CharField(max_length=100, blank=True)
    parent_phone = models.CharField(max_length=15, blank=True)
    aadhaar_no = models.CharField(max_length=12, blank=True)
    emis_no = models.CharField(max_length=20, blank=True)
    umis_no = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.name


class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.name


class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    date = models.DateField()
    present = models.BooleanField(default=True)

    class Meta:
        unique_together = ('student', 'subject', 'date')


class Marks(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    marks = models.IntegerField()

    class Meta:
        unique_together = ('student', 'subject')


class Notice(models.Model):
    title = models.CharField(max_length=150)
    message = models.TextField()
    posted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Timetable(models.Model):
    DAYS = [(1, 'Mon'), (2, 'Tue'), (3, 'Wed'), (4, 'Thu'), (5, 'Fri'), (6, 'Sat')]
    year = models.IntegerField(default=1)
    day = models.IntegerField(choices=DAYS)
    period = models.IntegerField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    staff = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.CharField(max_length=20, blank=True)
    cancelled = models.BooleanField(default=False)

    class Meta:
        unique_together = ('year', 'day', 'period')