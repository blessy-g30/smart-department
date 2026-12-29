from django.urls import path
from . import views, pwa

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('attendance/', views.mark_attendance, name='attendance'),
    path('timetable/', views.timetable, name='timetable'),
    path('notices/', views.notices, name='notices'),
    path('manifest.json', pwa.manifest),
    path('sw.js', pwa.service_worker),
    path('icon-<int:size>.png', pwa.icon),
]