from datetime import date
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from students.models import Student
from .models import Attendance


@login_required
def mark_attendance(request):
    if request.user.role not in ('teacher', 'admin'):
        raise PermissionDenied("Only teachers and administrators can mark attendance.")

    selected_date_str = request.GET.get('date') or request.POST.get('date') or date.today().isoformat()
    selected_date = date.fromisoformat(selected_date_str)
    students = Student.objects.select_related('parent').order_by('class_name', 'section', 'roll_number')

    if request.method == 'POST':
        for student in students:
            status = request.POST.get(f'status_{student.id}', Attendance.Status.PRESENT)
            remarks = request.POST.get(f'remarks_{student.id}', '').strip()
            record, _ = Attendance.objects.get_or_create(
                student=student,
                date=selected_date,
                defaults={'status': status, 'remarks': remarks, 'marked_by': request.user},
            )
            record.status = status
            record.remarks = remarks
            record.marked_by = request.user
            record.save()

        messages.success(request, f"Attendance saved for {selected_date.strftime('%d %b %Y')}.")
        return redirect(f"{request.path}?date={selected_date.isoformat()}")

    existing = {
        rec.student_id: rec
        for rec in Attendance.objects.filter(date=selected_date)
    }
    rows = [(student, existing.get(student.id)) for student in students]

    return render(request, 'attendance/mark_attendance.html', {
        'selected_date': selected_date.isoformat(),
        'rows': rows,
        'status_choices': Attendance.Status.choices,
    })


@login_required
def parent_attendance_view(request):
    if request.user.role != 'parent':
        raise PermissionDenied("This page is restricted to parent accounts.")

    children = Student.objects.filter(parent=request.user).order_by('first_name')
    records = (
        Attendance.objects.filter(student__in=children)
        .select_related('student')
        .order_by('-date')[:30]
    )

    return render(request, 'attendance/parent_attendance.html', {
        'children': children,
        'records': records,
    })