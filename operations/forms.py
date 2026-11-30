import re

from django import forms
from django.contrib.admin.widgets import AdminDateWidget
from django.core.exceptions import ValidationError
from django.forms import inlineformset_factory

from .models import Driver, DriverTraining, StockMovement, StockProduct, Vehicle


def normalize_digits(value):
    if not value:
        return ""
    return re.sub(r"\D", "", value)


class DriverAdminForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = "__all__"
        widgets = {
            "birth_date": AdminDateWidget(attrs={"placeholder": "DD/MM/AAAA"}),
            "cnh_expiration": AdminDateWidget(attrs={"placeholder": "DD/MM/AAAA"}),
            "hire_date": AdminDateWidget(attrs={"placeholder": "DD/MM/AAAA"}),
            "salary": forms.NumberInput(attrs={"step": "0.01", "min": "0", "placeholder": "0,00"}),
            "profile_photo": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["driver_code"].help_text = "Somente números."
        self.fields["driver_code"].required = True
        self.fields["cpf"].help_text = "Informe apenas números. Exibição: xxx.xxx.xxx-xx."
        self.fields["phone_number"].help_text = "Informe apenas números. Exibição: (xx) x xxxx-xxxx."
        self.fields["emergency_phone_number"].help_text = "Informe apenas números. Exibição: (xx) x xxxx-xxxx."
        self.fields["birth_date"].input_formats = ["%d/%m/%Y", "%Y-%m-%d"]
        self.fields["cnh_expiration"].input_formats = ["%d/%m/%Y", "%Y-%m-%d"]
        self.fields["hire_date"].input_formats = ["%d/%m/%Y", "%Y-%m-%d"]

    def clean_driver_code(self):
        return normalize_digits(self.cleaned_data.get("driver_code"))

    def clean_cpf(self):
        return normalize_digits(self.cleaned_data.get("cpf"))

    def clean_phone_number(self):
        return normalize_digits(self.cleaned_data.get("phone_number"))

    def clean_emergency_phone_number(self):
        return normalize_digits(self.cleaned_data.get("emergency_phone_number"))


class DriverForm(forms.ModelForm):
    full_name = forms.CharField(min_length=10)
    cpf = forms.CharField(max_length=14)
    phone_number = forms.CharField(max_length=16)
    emergency_contact_name = forms.CharField(required=False, min_length=3)
    emergency_phone_number = forms.CharField(required=False, max_length=16)

    class Meta:
        model = Driver
        fields = [
            "full_name",
            "cpf",
            "birth_date",
            "phone_number",
            "email",
            "profile_photo",
            "cnh_expiration",
            "emergency_contact_name",
            "emergency_phone_number",
            "kinship_degree",
            "hire_date",
            "driver_code",
            "current_vehicle",
            "salary",
            "notes",
        ]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "cnh_expiration": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "hire_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "salary": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "profile_photo": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["full_name"].label = "Nome"
        self.fields["emergency_contact_name"].label = "Nome"
        self.fields["driver_code"].label = "Código Motorista"
        self.fields["current_vehicle"].label = "Veículo Atual"
        self.fields["notes"].label = "Observações"
        self.fields["full_name"].required = True
        self.fields["cpf"].required = True
        self.fields["birth_date"].required = True
        self.fields["phone_number"].required = True
        self.fields["cnh_expiration"].required = True
        self.fields["email"].required = False
        self.fields["emergency_contact_name"].required = False
        self.fields["emergency_phone_number"].required = False
        self.fields["kinship_degree"].required = True
        self.fields["hire_date"].required = True
        self.fields["driver_code"].required = True
        self.fields["current_vehicle"].required = False
        self.fields["salary"].required = True
        self.fields["notes"].required = False
        self.fields["birth_date"].input_formats = ["%d/%m/%Y", "%Y-%m-%d"]
        self.fields["cnh_expiration"].input_formats = ["%d/%m/%Y", "%Y-%m-%d"]
        self.fields["hire_date"].input_formats = ["%d/%m/%Y", "%Y-%m-%d"]
        self.fields["cpf"].help_text = "Informe apenas números. Exibição: xxx.xxx.xxx-xx."
        self.fields["phone_number"].help_text = "Informe apenas números. Exibição: (xx) x xxxx-xxxx."
        self.fields["emergency_phone_number"].help_text = "Informe apenas números. Exibição: (xx) x xxxx-xxxx."
        self.fields["driver_code"].help_text = "Somente números."
        self.fields["full_name"].widget.attrs.update({"minlength": "10", "placeholder": "Nome completo do motorista"})
        self.fields["emergency_contact_name"].widget.attrs.update({"minlength": "3", "placeholder": "Nome do contato de emergência"})
        self.fields["cpf"].widget.attrs.update({"inputmode": "numeric", "maxlength": "14", "data-mask": "cpf", "placeholder": "111.111.111-11"})
        self.fields["phone_number"].widget.attrs.update({"inputmode": "numeric", "maxlength": "16", "data-mask": "phone", "placeholder": "(11) 1 1111-1111"})
        self.fields["emergency_phone_number"].widget.attrs.update({"inputmode": "numeric", "maxlength": "16", "data-mask": "phone", "placeholder": "(11) 1 1111-1111"})

    def clean_driver_code(self):
        return normalize_digits(self.cleaned_data.get("driver_code"))

    def clean_full_name(self):
        value = (self.cleaned_data.get("full_name") or "").strip()
        if len(value) < 10:
            raise ValidationError("Informe um nome com pelo menos 10 caracteres.")
        return value


    def clean_cpf(self):
        value = normalize_digits(self.cleaned_data.get("cpf"))
        if len(value) != 11:
            raise ValidationError("Informe um CPF com 11 dígitos.")
        return value

    def clean_phone_number(self):
        value = normalize_digits(self.cleaned_data.get("phone_number"))
        if len(value) != 11:
            raise ValidationError("Informe um contato com 11 dígitos.")
        return value

    def clean_emergency_contact_name(self):
        value = (self.cleaned_data.get("emergency_contact_name") or "").strip()
        if value and len(value) < 3:
            raise ValidationError("Informe um nome de emergência com pelo menos 3 caracteres.")
        return value

    def clean_emergency_phone_number(self):
        value = normalize_digits(self.cleaned_data.get("emergency_phone_number"))
        if value and len(value) != 11:
            raise ValidationError("Informe um contato de emergência com 11 dígitos.")
        return value


class DriverTrainingForm(forms.ModelForm):
    class Meta:
        model = DriverTraining
        fields = ["name", "institution", "issue_date", "expiration_date"]
        widgets = {
            "issue_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "expiration_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in ("issue_date", "expiration_date"):
            self.fields[field].input_formats = ["%Y-%m-%d", "%d/%m/%Y"]

    def clean(self):
        data = super().clean()
        issue, expiration = data.get("issue_date"), data.get("expiration_date")
        if issue and expiration and expiration < issue:
            self.add_error("expiration_date", "A validade deve ser igual ou posterior à emissão.")
        return data


DriverTrainingFormSet = inlineformset_factory(
    Driver, DriverTraining, form=DriverTrainingForm, extra=1, can_delete=True
)


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = [
            "plate",
            "vehicle_type",
            "brand",
            "model",
            "manufacture_year",
            "document_file",
            "vehicle_photo",
            "acquisition_date",
            "acquisition_mileage",
            "current_mileage",
            "status",
        ]
        widgets = {
            "acquisition_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "document_file": forms.ClearableFileInput(attrs={"accept": ".pdf,image/*"}),
            "vehicle_photo": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["acquisition_date"].input_formats = ["%d/%m/%Y", "%Y-%m-%d"]
        self.fields["plate"].help_text = "Ex.: ABC1D23."
        self.fields["manufacture_year"].help_text = "Informe o ano de fabricação com 4 dígitos."
        self.fields["acquisition_mileage"].help_text = "Quilometragem do veículo no momento da aquisição."
        self.fields["current_mileage"].help_text = "Quilometragem atual mais recente do veículo."
        self.fields["document_file"].help_text = "Aceita PDF e imagens do documento."
        self.fields["vehicle_photo"].help_text = "Envie uma foto atual do veículo."

    def clean_plate(self):
        value = (self.cleaned_data.get("plate") or "").strip().upper().replace("-", "")
        return value


class StockProductForm(forms.ModelForm):
    class Meta:
        model = StockProduct
        fields = ["code", "name", "unit", "minimum_quantity", "unit_cost", "sale_price", "supplier_name", "status"]
        widgets = {
            "minimum_quantity": forms.NumberInput(attrs={"min": "0", "step": "0.001"}),
            "unit_cost": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "sale_price": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = True


class StockMovementForm(forms.ModelForm):
    product = forms.CharField(label="Produto (código ou nome)", widget=forms.TextInput(attrs={"list": "stock-product-options", "placeholder": "Digite o código ou nome do produto", "autocomplete": "off"}))

    class Meta:
        model = StockMovement
        exclude = ["responsible", "total_value", "created_at"]
        widgets = {
            "movement_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "quantity": forms.NumberInput(attrs={"step": "0.001", "min": "0.001"}),
            "unit_value": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["movement_date"].input_formats = ["%Y-%m-%d", "%d/%m/%Y"]
        self.active_products = StockProduct.objects.filter(status=StockProduct.Status.ACTIVE).order_by("name")
        self.fields["vehicle"].required = False
        self.fields["destination"].required = False
        self.fields["notes"].required = False
        self.fields["vehicle"].queryset = Vehicle.objects.filter(status=Vehicle.Status.ACTIVE)

    def clean_product(self):
        value = (self.cleaned_data["product"] or "").strip()
        products = self.active_products
        product = products.filter(code__iexact=value).first() or products.filter(name__iexact=value).first()
        if not product and " — " in value:
            code, name = value.split(" — ", 1)
            product = products.filter(code__iexact=code, name__iexact=name).first()
        if not product:
            raise ValidationError("Selecione um produto ativo pelo código ou nome.")
        return product

    def clean(self):
        data = super().clean()
        kind, reason = data.get("movement_type"), data.get("reason")
        if kind == StockMovement.Type.IN and reason not in {StockMovement.Reason.PURCHASE, StockMovement.Reason.RETURN, StockMovement.Reason.ADJUSTMENT}:
            self.add_error("reason", "Selecione um motivo de entrada válido.")
        if kind == StockMovement.Type.OUT and reason not in {StockMovement.Reason.OWN_MAINTENANCE, StockMovement.Reason.CUSTOMER_SERVICE, StockMovement.Reason.SALE, StockMovement.Reason.LOSS, StockMovement.Reason.ADJUSTMENT}:
            self.add_error("reason", "Selecione um motivo de saída válido.")
        if kind == StockMovement.Type.OUT and reason == StockMovement.Reason.OWN_MAINTENANCE and not data.get("vehicle"):
            self.add_error("vehicle", "Informe o veículo relacionado à manutenção.")
        return data
