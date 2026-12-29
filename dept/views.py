from datetime import date
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Student, Subject, Attendance, Marks, Notice, Timetable

DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']


def get_role(user):
    if hasattr(user, 'profile'):
        return user.profile.role
    return 'admin' if user.is_superuser else None


def percent(student):
    total = Attendance.objects.filter(student=student).count()
    if not total:
        return 0
    present = Attendance.objects.filter(student=student, present=True).count()
    return round(present * 100 / total)


def login_view(request):
    if request.method == 'POST':
        user = authenticate(request, username=request.POST['username'],
                            password=request.POST['password'])
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Wrong username or password.')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    role = get_role(request.user)
    ctx = {'role': role, 'notices': Notice.objects.order_by('-created')[:5]}
    if role in ('admin', 'staff'):
        rows = [{'s': s, 'p': percent(s)} for s in Student.objects.all()]
        ctx.update(rows=rows, count=len(rows),
                   low=[r for r in rows if r['p'] < 75])
    elif role == 'student':
        s = Student.objects.filter(user=request.user).first()
        ctx['student'] = s
        if s:
            ctx['p'] = percent(s)
            ctx['marks'] = Marks.objects.filter(student=s)
    return render(request, 'dashboard.html', ctx)


@login_required
def mark_attendance(request):
    if get_role(request.user) not in ('admin', 'staff'):
        return redirect('dashboard')
    students = Student.objects.all()
    if request.method == 'POST':
        subject = Subject.objects.get(id=request.POST['subject'])
        present_ids = request.POST.getlist('present')
        for s in students:
            Attendance.objects.update_or_create(
                student=s, subject=subject, date=date.today(),
                defaults={'present': str(s.id) in present_ids})
        messages.success(request, 'Attendance saved.')
        return redirect('dashboard')
    return render(request, 'attendance.html',
                  {'students': students, 'subjects': Subject.objects.all()})


@login_required
def notices(request):
    role = get_role(request.user)
    if request.method == 'POST' and role == 'admin':
        if 'delete' in request.POST:
            Notice.objects.filter(id=request.POST['delete']).delete()
            messages.success(request, 'Notice removed.')
        else:
            title = request.POST.get('title', '').strip()
            message = request.POST.get('message', '').strip()
            if title and message:
                Notice.objects.create(title=title, message=message, posted_by=request.user)
                messages.success(request, 'Notice posted. Everyone can see it now.')
            else:
                messages.error(request, 'Enter a title and a message.')
        return redirect('notices')
    return render(request, 'notices.html',
                  {'role': role, 'notices': Notice.objects.order_by('-created')})


@login_required
def timetable(request):
    role = get_role(request.user)
    year = int(request.GET.get('year') or 1)
    if role == 'student':
        me = Student.objects.filter(user=request.user).first()
        if me:
            year = me.year

    if request.method == 'POST':
        if 'cancel' in request.POST:
            e = Timetable.objects.filter(id=request.POST['cancel']).first()
            if e and (role == 'admin' or e.staff_id == request.user.id):
                e.cancelled = not e.cancelled
                e.save()
                year = e.year
                messages.success(request, 'Class cancelled.' if e.cancelled else 'Class restored.')
        elif role == 'admin' and 'delete' in request.POST:
            Timetable.objects.filter(id=request.POST['delete']).delete()
            messages.success(request, 'Period removed.')
        elif role == 'admin':
            year = int(request.POST['year'])
            day, period = int(request.POST['day']), int(request.POST['period'])
            room = request.POST.get('room', '').strip()
            staff = User.objects.get(id=request.POST['staff'])
            same_time = Timetable.objects.filter(day=day, period=period).exclude(year=year)
            if same_time.filter(staff=staff).exists():
                messages.error(request, '%s is already teaching another year at this time.'
                               % (staff.first_name or staff.username))
            elif room and same_time.filter(room__iexact=room).exists():
                messages.error(request, 'Room %s is already used at this time.' % room)
            else:
                Timetable.objects.update_or_create(
                    year=year, day=day, period=period,
                    defaults={'subject_id': request.POST['subject'], 'staff': staff,
                              'room': room, 'cancelled': False})
                messages.success(request, 'Timetable updated.')
        return redirect('/timetable/?year=%s' % year)

    entries = {}
    for e in Timetable.objects.filter(year=year).select_related('subject', 'staff'):
        e.can = role == 'admin' or e.staff_id == request.user.id
        entries[(e.day, e.period)] = e
    grid = [{'day': DAYS[d - 1], 'cells': [entries.get((d, p)) for p in range(1, 7)]}
            for d in range(1, 7)]
    return render(request, 'timetable.html', {
        'role': role, 'year': year, 'grid': grid, 'periods': range(1, 7),
        'years': [1, 2, 3, 4], 'days': list(enumerate(DAYS, 1)),
        'subjects': Subject.objects.all(),
        'staff_list': User.objects.filter(profile__role='staff'),
    })