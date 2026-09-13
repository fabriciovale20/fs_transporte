from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.models import User
from operations.models import Driver, Expense, Fueling, MonthlyBilling, ServiceOrder, Vehicle


@login_required
def dashboard(request):
    context = {
        "drivers_count": Driver.objects.count(),
        "vehicles_count": Vehicle.objects.count(),
        "billings_count": MonthlyBilling.objects.count(),
        "open_service_orders": ServiceOrder.objects.exclude(status=ServiceOrder.Status.COMPLETED).count(),
        "pending_expenses": Expense.objects.exclude(status=Expense.Status.PAID).count(),
        "fuelings_count": Fueling.objects.count(),
        "is_administrator": request.user.role == User.Role.ADMINISTRATOR,
    }
    return render(request, "dashboard.html", context)
