from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('mark/', views.mark_attendance, name='mark'),
    path('my-children/', views.parent_attendance_view, name='parent_view'),
]