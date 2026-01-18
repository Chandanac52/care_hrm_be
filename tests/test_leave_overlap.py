import pytest
from datetime import date
from django.core.exceptions import ValidationError

from hrm.models.leave_request import LeaveRequest
from hrm.models.leave_type import LeaveType
from hrm.models.leave_balance import LeaveBalance
from hrm.models.employee_profile import Employee
from care.users.models import User


@pytest.mark.django_db
def test_overlapping_leave_not_allowed():
    # Create user and employee
    user = User.objects.create(username="testuser")
    employee = Employee.objects.create(user=user)

    # Create the type of leave here
    leave_type = LeaveType.objects.create(name="Casual Leave")

    # Create leave balance
    LeaveBalance.objects.create(
        employee=employee,
        leave_type=leave_type,
        balance=10
    )

    # Here Create an existing approved leave
    LeaveRequest.objects.create(
        employee=employee,
        leave_type=leave_type,
        start_date=date(2026, 1, 10),
        end_date=date(2026, 1, 12),
        days_requested=3,
        status="approved"
    )

    # An Attempt to create overlapping leave
    overlapping_leave = LeaveRequest(
        employee=employee,
        leave_type=leave_type,
        start_date=date(2026, 1, 11),
        end_date=date(2026, 1, 13),
        days_requested=3,
        status="approved"
    )

    # Overlapping leave raise ValidationError
    with pytest.raises(ValidationError):
        overlapping_leave.save()
