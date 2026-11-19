from django.contrib import admin
from django.utils.html import format_html

from .forms import DriverAdminForm
from .models import (
    Driver,
    DriverTraining,
    Expense,
    Fueling,
    MonthlyBilling,
    Payroll,
    ServiceOrder,
    SiloRental,
    StockCategory,
    StockProduct,
    StockMovement,
    Vehicle,
)


class DriverTrainingInline(admin.TabularInline):
    model = DriverTraining
    extra = 0


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    form = DriverAdminForm
    list_display = ("driver_code", "full_name", "formatted_cpf_display", "formatted_phone_display", "current_vehicle", "salary", "status", "hire_date")
    search_fields = ("driver_code", "full_name", "cpf", "cnh", "phone_number", "email")
    list_filter = ("status", "hire_date")
    readonly_fields = ("profile_photo_preview",)
    autocomplete_fields = ("user", "current_vehicle")
    fieldsets = (
        ("Dados principais", {"fields": ("driver_code", "full_name", "cpf", "birth_date", "phone_number", "profile_photo", "profile_photo_preview")}),
        ("Documentação e vínculo", {"fields": ("cnh", "cnh_expiration", "hire_date", "salary", "status", "user")}),
        ("Operação", {"fields": ("current_vehicle", "email")}),
        ("Emergência", {"fields": ("emergency_contact_name", "emergency_phone_number", "kinship_degree")}),
        ("Observações", {"fields": ("notes",)}),
    )
    inlines = [DriverTrainingInline]

    @admin.display(description="CPF")
    def formatted_cpf_display(self, obj):
        return obj.formatted_cpf

    @admin.display(description="Contato")
    def formatted_phone_display(self, obj):
        return obj.formatted_phone_number

    @admin.display(description="Foto atual")
    def profile_photo_preview(self, obj):
        if not obj or not obj.profile_photo:
            return "Nenhuma foto enviada."
        return format_html('<img src="{}" style="max-height: 140px; border-radius: 10px;" />', obj.profile_photo.url)


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("plate", "model", "brand", "vehicle_type", "status", "assigned_driver")
    search_fields = ("plate", "renavam", "brand", "model")
    list_filter = ("vehicle_type", "status", "fuel_type")
    autocomplete_fields = ("assigned_driver",)


@admin.register(StockCategory)
class StockCategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(StockProduct)
class StockProductAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "category", "quantity", "minimum_quantity", "unit_cost", "status")
    search_fields = ("code", "name", "supplier_name")
    list_filter = ("category", "status")
    readonly_fields = ("quantity",)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("movement_date", "product", "movement_type", "quantity", "total_value", "responsible")
    search_fields = ("product__code", "product__name", "destination")
    list_filter = ("movement_type", "reason", "movement_date")
    readonly_fields = ("total_value", "created_at")
    date_hierarchy = "movement_date"


@admin.register(MonthlyBilling)
class MonthlyBillingAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "reference_month", "vehicle", "driver", "net_amount", "status")
    search_fields = ("customer_name", "description")
    list_filter = ("status", "reference_month")
    date_hierarchy = "reference_month"


@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = ("driver", "reference_month", "total_amount", "status", "payment_date")
    search_fields = ("driver__full_name",)
    list_filter = ("status", "reference_month")
    date_hierarchy = "reference_month"


@admin.register(Fueling)
class FuelingAdmin(admin.ModelAdmin):
    list_display = ("fuel_date", "vehicle", "driver", "station_name", "quantity_liters", "total_amount")
    search_fields = ("vehicle__plate", "driver__full_name", "station_name", "receipt_number")
    list_filter = ("fuel_date",)
    date_hierarchy = "fuel_date"


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("expense_date", "description", "category", "amount", "status", "vehicle", "driver")
    search_fields = ("description", "supplier_name", "vehicle__plate", "driver__full_name")
    list_filter = ("category", "status", "expense_date")
    date_hierarchy = "expense_date"


@admin.register(ServiceOrder)
class ServiceOrderAdmin(admin.ModelAdmin):
    list_display = ("id", "opened_at", "vehicle", "workshop_name", "status", "estimated_cost", "final_cost")
    search_fields = ("vehicle__plate", "description", "workshop_name")
    list_filter = ("status", "opened_at")
    date_hierarchy = "opened_at"


@admin.register(SiloRental)
class SiloRentalAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "silo_identifier", "start_date", "end_date", "monthly_amount", "status")
    search_fields = ("customer_name", "silo_identifier")
    list_filter = ("status", "start_date")
    date_hierarchy = "start_date"
