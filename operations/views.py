from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User

from .forms import DriverForm, VehicleForm
from .models import Driver, Vehicle


def can_manage_drivers(user):
    return user.is_authenticated and user.role in {User.Role.ADMINISTRATOR, User.Role.SUPERVISOR}


def can_manage_vehicles(user):
    return user.is_authenticated and user.role in {User.Role.ADMINISTRATOR, User.Role.SUPERVISOR}


def can_view_platform(user):
    return user.is_authenticated and user.role in {
        User.Role.ADMINISTRATOR,
        User.Role.SUPERVISOR,
        User.Role.DRIVER,
    }


@login_required
@user_passes_test(can_manage_drivers, login_url="dashboard")
def driver_list(request):
    search = request.GET.get("q", "").strip()
    drivers = Driver.objects.select_related("current_vehicle").all().order_by("full_name")
    if search:
        drivers = drivers.filter(
            Q(full_name__icontains=search)
            | Q(driver_code__icontains=search)
            | Q(cpf__icontains=search)
        )
    context = {"drivers": drivers, "search": search}
    return render(request, "operations/driver_list.html", context)


@login_required
@user_passes_test(can_manage_drivers, login_url="dashboard")
def driver_create(request):
    if request.method == "POST":
        form = DriverForm(request.POST, request.FILES)
        if form.is_valid():
            driver = form.save()
            messages.success(request, f"Motorista {driver.full_name} cadastrado com sucesso.")
            return redirect("driver_list")
    else:
        form = DriverForm()
    return render(request, "operations/driver_form.html", {"form": form, "page_title": "Cadastrar Motorista"})


@login_required
@user_passes_test(can_manage_drivers, login_url="dashboard")
def driver_update(request, pk):
    driver = get_object_or_404(Driver, pk=pk)
    if request.method == "POST":
        form = DriverForm(request.POST, request.FILES, instance=driver)
        if form.is_valid():
            driver = form.save()
            messages.success(request, f"Motorista {driver.full_name} atualizado com sucesso.")
            return redirect("driver_list")
    else:
        form = DriverForm(instance=driver)
    return render(
        request,
        "operations/driver_form.html",
        {"form": form, "page_title": "Editar Motorista", "driver": driver},
    )


@login_required
@user_passes_test(can_manage_drivers, login_url="dashboard")
def driver_detail(request, pk):
    driver = get_object_or_404(Driver.objects.select_related("current_vehicle"), pk=pk)
    return render(request, "operations/driver_detail.html", {"driver": driver})


@login_required
@user_passes_test(can_manage_drivers, login_url="dashboard")
def driver_delete(request, pk):
    driver = get_object_or_404(Driver, pk=pk)
    if request.method == "POST":
        full_name = driver.full_name
        driver.delete()
        messages.success(request, f"Motorista {full_name} removido com sucesso.")
        return redirect("driver_list")
    return render(request, "operations/driver_confirm_delete.html", {"driver": driver})


@login_required
@user_passes_test(can_manage_vehicles, login_url="dashboard")
def vehicle_list(request):
    search = request.GET.get("q", "").strip()
    vehicles = Vehicle.objects.select_related("assigned_driver").all().order_by("-registration_date", "plate")
    if search:
        vehicles = vehicles.filter(
            Q(plate__icontains=search)
            | Q(brand__icontains=search)
            | Q(model__icontains=search)
        )
    context = {"vehicles": vehicles, "search": search}
    return render(request, "operations/vehicle_list.html", context)


@login_required
@user_passes_test(can_manage_vehicles, login_url="dashboard")
def vehicle_create(request):
    if request.method == "POST":
        form = VehicleForm(request.POST, request.FILES)
        if form.is_valid():
            vehicle = form.save()
            messages.success(request, f"Veículo {vehicle.plate} cadastrado com sucesso.")
            return redirect("vehicle_list")
    else:
        form = VehicleForm()
    return render(request, "operations/vehicle_form.html", {"form": form, "page_title": "Cadastrar Veículo"})


@login_required
@user_passes_test(can_manage_vehicles, login_url="dashboard")
def vehicle_update(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == "POST":
        form = VehicleForm(request.POST, request.FILES, instance=vehicle)
        if form.is_valid():
            vehicle = form.save()
            messages.success(request, f"Veículo {vehicle.plate} atualizado com sucesso.")
            return redirect("vehicle_list")
    else:
        form = VehicleForm(instance=vehicle)
    return render(
        request,
        "operations/vehicle_form.html",
        {"form": form, "page_title": "Editar Veículo", "vehicle": vehicle},
    )


@login_required
@user_passes_test(can_manage_vehicles, login_url="dashboard")
def vehicle_detail(request, pk):
    vehicle = get_object_or_404(Vehicle.objects.select_related("assigned_driver"), pk=pk)
    return render(request, "operations/vehicle_detail.html", {"vehicle": vehicle})


@login_required
@user_passes_test(can_manage_vehicles, login_url="dashboard")
def vehicle_delete(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    if request.method == "POST":
        plate = vehicle.plate
        vehicle.delete()
        messages.success(request, f"Veículo {plate} removido com sucesso.")
        return redirect("vehicle_list")
    return render(request, "operations/vehicle_confirm_delete.html", {"vehicle": vehicle})
