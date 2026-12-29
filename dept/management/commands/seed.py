from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from dept.models import Profile, Student, Subject, Marks, Notice

PWD = 'Department2026'


class Command(BaseCommand):
    def handle(self, *args, **opts):
        admin = User.objects.filter(is_superuser=True).first()
        if admin:
            Profile.objects.update_or_create(user=admin, defaults={'role': 'admin'})

        for uname, fname in [('staff1', 'Ravi'), ('staff2', 'Lakshmi'), ('staff3', 'Suresh')]:
            staff, _ = User.objects.get_or_create(username=uname)
            staff.first_name = fname
            staff.set_password(PWD)
            staff.save()
            Profile.objects.update_or_create(user=staff, defaults={'role': 'staff'})

        subjects = []
        for name, code in [('Maths', 'MA101'), ('Programming', 'CS101'), ('DBMS', 'CS102')]:
            sub, _ = Subject.objects.get_or_create(code=code, defaults={'name': name})
            subjects.append(sub)

        people = [('Arun Kumar', '21CS001', [78, 85, 72]), ('Divya S', '21CS002', [91, 88, 90]),
                  ('Karthick R', '21CS003', [55, 61, 48]), ('Meena P', '21CS004', [70, 74, 68])]
        for name, reg, scores in people:
            u, _ = User.objects.get_or_create(username=reg.lower())
            u.set_password(PWD)
            u.save()
            Profile.objects.update_or_create(user=u, defaults={'role': 'student'})
            s = Student.objects.filter(reg_no__iexact=reg).first() or Student(reg_no=reg)
            s.name, s.user = name, u
            s.save()
            for sub, sc in zip(subjects, scores):
                Marks.objects.get_or_create(student=s, subject=sub, defaults={'marks': sc})

        if not Notice.objects.exists():
            Notice.objects.create(title='Internal Test', message='Test starts next Monday.', posted_by=admin)

        self.stdout.write('Done')