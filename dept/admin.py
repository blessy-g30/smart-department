from django.contrib import admin
from .models import Profile, Student, Subject, Attendance, Marks, Notice

for m in (Profile, Student, Subject, Attendance, Marks, Notice):
    admin.site.register(m)
