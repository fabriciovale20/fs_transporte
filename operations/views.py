from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from django.db.models import F, Q, Sum
from django.utils.dateparse import parse_date
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User

from .forms import DriverForm, DriverTrainingFormSet, StockMovementForm, StockProductForm, VehicleForm
from .models import Driver, StockCategory, StockMovement, StockProduct, Vehicle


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


def can_manage_stock(user):
    return user.is_authenticated and user.role in {User.Role.ADMINISTRATOR, User.Role.SUPERVISOR}


@login_required
@user_passes_test(can_manage_stock, login_url="dashboard")
def stock_dashboard(request):
    products = StockProduct.objects.all()
    low_stock = products.filter(status=StockProduct.Status.ACTIVE, quantity__lte=F("minimum_quantity"))
    context = {
        "product_count": products.count(),
        "items_total": products.filter(status=StockProduct.Status.ACTIVE).aggregate(total=Sum("quantity", default=Decimal("0")))["total"],
        "stock_value": sum((p.quantity * p.unit_cost for p in products.filter(status=StockProduct.Status.ACTIVE)), 0),
        "low_stock": low_stock,
        "out_of_stock": products.filter(status=StockProduct.Status.ACTIVE, quantity=0),
        "latest_movements": StockMovement.objects.select_related("product", "responsible", "vehicle")[:8],
    }
    return render(request, "operations/stock_dashboard.html", context)


@login_required
@user_passes_test(can_manage_stock, login_url="dashboard")
def stock_product_list(request):
    products = StockProduct.objects.select_related("category")
    search, category, status = request.GET.get("q", "").strip(), request.GET.get("categoria", ""), request.GET.get("status", "")
    if search:
        products = products.filter(Q(code__icontains=search) | Q(name__icontains=search) | Q(supplier_name__icontains=search))
    if category:
        products = products.filter(category_id=category)
    if status:
        products = products.filter(status=status)
    return render(request, "operations/stock_products.html", {"products": products, "categories": StockCategory.objects.all(), "search": search, "selected_category": category, "selected_status": status})


@login_required
@user_passes_test(can_manage_stock, login_url="dashboard")
def stock_product_create(request):
    form = StockProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        return redirect("stock_product_detail", pk=product.pk)
    return render(request, "operations/stock_product_form.html", {"form": form, "page_title": "Cadastrar produto"})


@login_required
@user_passes_test(can_manage_stock, login_url="dashboard")
def stock_product_update(request, pk):
    product = get_object_or_404(StockProduct, pk=pk)
    form = StockProductForm(request.POST or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("stock_product_detail", pk=product.pk)
    return render(request, "operations/stock_product_form.html", {"form": form, "page_title": "Editar produto", "product": product})


@login_required
@user_passes_test(can_manage_stock, login_url="dashboard")
def stock_product_detail(request, pk):
    product = get_object_or_404(StockProduct.objects.select_related("category"), pk=pk)
    return render(request, "operations/stock_product_detail.html", {"product": product, "movements": product.movements.select_related("responsible", "vehicle")[:20]})


@login_required
@user_passes_test(can_manage_stock, login_url="dashboard")
def stock_movement_create(request):
    form = StockMovementForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            with transaction.atomic():
                product = StockProduct.objects.select_for_update().get(pk=data["product"].pk)
                quantity = data["quantity"]
                total = quantity * data["unit_value"]
                if data["movement_type"] == StockMovement.Type.OUT and quantity > product.quantity:
                    raise ValueError(f"Saldo insuficiente. Disponível: {product.quantity} {product.unit}.")
                if data["movement_type"] == StockMovement.Type.IN:
                    old_value = product.quantity * product.unit_cost
                    new_quantity = product.quantity + quantity
                    if data["reason"] == StockMovement.Reason.PURCHASE:
                        product.unit_cost = ((old_value + total) / new_quantity).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                    product.quantity = new_quantity
                else:
                    product.quantity -= quantity
                product.save(update_fields=["quantity", "unit_cost", "updated_at"])
                movement = form.save(commit=False)
                movement.product = product
                movement.responsible = request.user
                movement.total_value = total
                movement.save()
            return redirect("stock_movement_list")
        except ValueError as error:
            form.add_error("quantity", str(error))
    return render(request, "operations/stock_movement_form.html", {"form": form})


@login_required
@user_passes_test(can_manage_stock, login_url="dashboard")
def stock_movement_list(request):
    movements = StockMovement.objects.select_related("product", "product__category", "responsible", "vehicle")
    filters = {"start": request.GET.get("inicio", ""), "end": request.GET.get("fim", ""), "product": request.GET.get("produto", ""), "category": request.GET.get("categoria", ""), "type": request.GET.get("tipo", ""), "responsible": request.GET.get("responsavel", ""), "reason": request.GET.get("motivo", "")}
    if d := parse_date(filters["start"]): movements = movements.filter(movement_date__gte=d)
    if d := parse_date(filters["end"]): movements = movements.filter(movement_date__lte=d)
    if filters["product"]: movements = movements.filter(product_id=filters["product"])
    if filters["category"]: movements = movements.filter(product__category_id=filters["category"])
    if filters["type"]: movements = movements.filter(movement_type=filters["type"])
    if filters["responsible"]: movements = movements.filter(responsible_id=filters["responsible"])
    if filters["reason"]: movements = movements.filter(reason=filters["reason"])
    from accounts.models import User
    return render(request, "operations/stock_movements.html", {"movements": movements, "filters": filters, "products": StockProduct.objects.all(), "categories": StockCategory.objects.all(), "users": User.objects.filter(stock_movements__isnull=False).distinct(), "types": StockMovement.Type.choices, "reasons": StockMovement.Reason.choices})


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
        training_formset = DriverTrainingFormSet(request.POST, instance=Driver())
        if form.is_valid() and training_formset.is_valid():
            driver = form.save()
            training_formset.instance = driver
            training_formset.save()
            messages.success(request, f"Motorista {driver.full_name} cadastrado com sucesso.")
            return redirect("driver_list")
    else:
        form = DriverForm()
        training_formset = DriverTrainingFormSet(instance=Driver())
    return render(request, "operations/driver_form.html", {"form": form, "training_formset": training_formset, "page_title": "Cadastrar Motorista"})


@login_required
@user_passes_test(can_manage_drivers, login_url="dashboard")
def driver_update(request, pk):
    driver = get_object_or_404(Driver, pk=pk)
    if request.method == "POST":
        form = DriverForm(request.POST, request.FILES, instance=driver)
        training_formset = DriverTrainingFormSet(request.POST, instance=driver)
        if form.is_valid() and training_formset.is_valid():
            driver = form.save()
            training_formset.instance = driver
            training_formset.save()
            messages.success(request, f"Motorista {driver.full_name} atualizado com sucesso.")
            return redirect("driver_list")
    else:
        form = DriverForm(instance=driver)
        training_formset = DriverTrainingFormSet(instance=driver)
    return render(
        request,
        "operations/driver_form.html",
        {"form": form, "training_formset": training_formset, "page_title": "Editar Motorista", "driver": driver},
    )


@login_required
@user_passes_test(can_manage_drivers, login_url="dashboard")
def driver_detail(request, pk):
    driver = get_object_or_404(Driver.objects.select_related("current_vehicle"), pk=pk)
    return render(request, "operations/driver_detail.html", {"driver": driver, "today": date.today()})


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
