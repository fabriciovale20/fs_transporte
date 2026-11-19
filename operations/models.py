from datetime import date

from django.conf import settings
from django.core.validators import FileExtensionValidator, MinValueValidator, RegexValidator
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField("criado em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)

    class Meta:
        abstract = True


class Driver(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Ativo"
        INACTIVE = "inactive", "Inativo"
        VACATION = "vacation", "Férias"
        LEAVE = "leave", "Afastado"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="driver_profile",
        verbose_name="usuário vinculado",
    )
    driver_code = models.CharField(
        "código do motorista",
        max_length=10,
        unique=True,
        null=True,
        blank=True,
        validators=[RegexValidator(r"^\d+$", "Informe apenas números.")],
    )
    full_name = models.CharField("nome completo", max_length=255)
    cpf = models.CharField(
        "CPF",
        max_length=11,
        unique=True,
        validators=[RegexValidator(r"^\d{11}$", "Informe o CPF com 11 números.")],
    )
    cnh = models.CharField("CNH", max_length=20, unique=True, blank=True)
    cnh_expiration = models.DateField("validade CNH")
    birth_date = models.DateField("data de nascimento")
    hire_date = models.DateField("data de contratação")
    phone_number = models.CharField(
        "contato",
        max_length=11,
        validators=[RegexValidator(r"^\d{10,11}$", "Informe um telefone com 10 ou 11 números.")],
    )
    email = models.EmailField("e-mail", blank=True)
    profile_photo = models.FileField(
        "foto do perfil",
        upload_to="drivers/profile_photos/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["png", "jpg", "jpeg", "webp", "gif"])],
    )
    emergency_contact_name = models.CharField("nome do contato de emergência", max_length=255, blank=True)
    emergency_phone_number = models.CharField(
        "contato de emergência",
        max_length=11,
        blank=True,
        validators=[RegexValidator(r"^\d{10,11}$", "Informe um telefone com 10 ou 11 números.")],
    )
    kinship_degree = models.CharField("grau de parentesco", max_length=100, blank=True)
    current_vehicle = models.ForeignKey(
        "Vehicle",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="drivers_in_use",
        verbose_name="veículo em uso",
    )
    salary = models.DecimalField(
        "salário",
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )
    status = models.CharField("status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    notes = models.TextField("observações", blank=True)

    class Meta:
        verbose_name = "motorista"
        verbose_name_plural = "motoristas"
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        Vehicle.objects.filter(assigned_driver=self).exclude(pk=self.current_vehicle_id).update(assigned_driver=None)
        if self.current_vehicle_id:
            Vehicle.objects.filter(pk=self.current_vehicle_id).update(assigned_driver=self)

    @property
    def formatted_cpf(self):
        if len(self.cpf) != 11:
            return self.cpf
        return f"{self.cpf[:3]}.{self.cpf[3:6]}.{self.cpf[6:9]}-{self.cpf[9:]}"

    @property
    def formatted_phone_number(self):
        return self._format_phone(self.phone_number)

    @property
    def formatted_emergency_phone_number(self):
        return self._format_phone(self.emergency_phone_number)

    @staticmethod
    def _format_phone(value):
        if not value:
            return ""
        if len(value) == 11:
            return f"({value[:2]}) {value[2]} {value[3:7]}-{value[7:]}"
        if len(value) == 10:
            return f"({value[:2]}) {value[2:6]}-{value[6:]}"
        return value


class DriverTraining(TimeStampedModel):
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE, related_name="trainings", verbose_name="motorista")
    name = models.CharField("curso ou capacitação", max_length=200)
    institution = models.CharField("instituição", max_length=200)
    issue_date = models.DateField("data de emissão")
    expiration_date = models.DateField("validade", null=True, blank=True)

    class Meta:
        verbose_name = "curso ou capacitação"
        verbose_name_plural = "cursos e capacitações"
        ordering = ["expiration_date", "-issue_date", "name"]

    def __str__(self):
        return f"{self.name} - {self.driver.full_name}"


class Vehicle(TimeStampedModel):
    class Type(models.TextChoices):
        TRUCK = "truck", "Caminhão"
        TRAILER = "trailer", "Carreta"
        CAR = "car", "Carro"

    class Status(models.TextChoices):
        ACTIVE = "active", "Ativo"
        INACTIVE = "inactive", "Inativo"

    registration_date = models.DateField("data de registro", default=date.today, editable=False)
    plate = models.CharField("placa", max_length=10, unique=True)
    renavam = models.CharField("RENAVAM", max_length=20, unique=True, null=True, blank=True)
    vehicle_type = models.CharField("tipo", max_length=20, choices=Type.choices, default=Type.TRUCK)
    brand = models.CharField("marca", max_length=100)
    model = models.CharField("modelo", max_length=100)
    manufacture_year = models.PositiveIntegerField("ano de fabricação")
    document_file = models.FileField(
        "documento do veículo",
        upload_to="vehicles/documents/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf", "png", "jpg", "jpeg", "webp"])],
    )
    vehicle_photo = models.FileField(
        "foto do veículo",
        upload_to="vehicles/photos/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["png", "jpg", "jpeg", "webp", "gif"])],
    )
    acquisition_date = models.DateField("data da aquisição", null=True, blank=True)
    acquisition_mileage = models.PositiveIntegerField("quilometragem na aquisição", default=0)
    model_year = models.PositiveIntegerField("ano do modelo", null=True, blank=True)
    color = models.CharField("cor", max_length=50, blank=True)
    fuel_type = models.CharField("combustível", max_length=50, blank=True)
    current_mileage = models.PositiveIntegerField("quilometragem atual", default=0)
    capacity = models.DecimalField("capacidade de carga (t)", max_digits=10, decimal_places=2, default=0)
    status = models.CharField("situação do veículo", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    assigned_driver = models.ForeignKey(
        Driver,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="vehicles",
        verbose_name="motorista responsável",
    )
    notes = models.TextField("observações", blank=True)

    class Meta:
        verbose_name = "veículo"
        verbose_name_plural = "veículos"
        ordering = ["-registration_date", "plate"]

    def __str__(self):
        return f"{self.plate} - {self.model}"


class StockCategory(models.Model):
    name = models.CharField("nome", max_length=100, unique=True)
    description = models.TextField("descrição", blank=True)

    class Meta:
        verbose_name = "categoria de estoque"
        verbose_name_plural = "categorias de estoque"
        ordering = ["name"]

    def __str__(self):
        return self.name


class StockProduct(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Ativo"
        INACTIVE = "inactive", "Inativo"

    code = models.CharField("código", max_length=50, unique=True)
    name = models.CharField("nome", max_length=200)
    category = models.ForeignKey(StockCategory, on_delete=models.PROTECT, null=True, blank=True, related_name="products", verbose_name="categoria")
    description = models.TextField("descrição", blank=True)
    unit = models.CharField("unidade de medida", max_length=10, default="UN")
    quantity = models.DecimalField("quantidade atual", max_digits=12, decimal_places=3, default=0, validators=[MinValueValidator(0)])
    minimum_quantity = models.DecimalField("estoque mínimo", max_digits=12, decimal_places=3, default=0, validators=[MinValueValidator(0)])
    unit_cost = models.DecimalField("custo unitário", max_digits=12, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    sale_price = models.DecimalField("valor de venda", max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    supplier_name = models.CharField("fornecedor", max_length=200, blank=True)
    location = models.CharField("localização", max_length=100, blank=True)
    status = models.CharField("status", max_length=10, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        verbose_name = "produto de estoque"
        verbose_name_plural = "produtos de estoque"
        ordering = ["name"]
        indexes = [models.Index(fields=["status", "category"])]

    def __str__(self):
        return f"{self.code} - {self.name}"


class StockMovement(models.Model):
    class Type(models.TextChoices):
        IN = "entrada", "Entrada"
        OUT = "saida", "Saída"

    class Reason(models.TextChoices):
        PURCHASE = "compra", "Compra"
        RETURN = "devolucao", "Devolução"
        OWN_MAINTENANCE = "manutencao_propria", "Manutenção de veículo próprio"
        CUSTOMER_SERVICE = "servico_cliente", "Serviço para cliente"
        SALE = "venda", "Venda"
        LOSS = "perda_avaria", "Perda ou avaria"
        ADJUSTMENT = "ajuste", "Ajuste de estoque"

    product = models.ForeignKey(StockProduct, on_delete=models.PROTECT, related_name="movements", verbose_name="produto")
    movement_type = models.CharField("tipo", max_length=10, choices=Type.choices)
    quantity = models.DecimalField("quantidade", max_digits=12, decimal_places=3, validators=[MinValueValidator(0.001)])
    unit_value = models.DecimalField("valor unitário", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    total_value = models.DecimalField("valor total", max_digits=14, decimal_places=2, default=0)
    reason = models.CharField("motivo", max_length=30, choices=Reason.choices)
    destination = models.CharField("destino", max_length=200, blank=True)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, null=True, blank=True, related_name="stock_movements", verbose_name="veículo")
    responsible = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="stock_movements", verbose_name="responsável")
    movement_date = models.DateField("data da movimentação", default=date.today)
    notes = models.TextField("observações", blank=True)
    created_at = models.DateTimeField("criado em", auto_now_add=True)

    class Meta:
        verbose_name = "movimentação de estoque"
        verbose_name_plural = "movimentações de estoque"
        ordering = ["-movement_date", "-id"]
        indexes = [models.Index(fields=["movement_date", "movement_type"])]

    def __str__(self):
        return f"{self.get_movement_type_display()} {self.product} ({self.quantity})"


class MonthlyBilling(TimeStampedModel):
    class Status(models.TextChoices):
        OPEN = "open", "Em aberto"
        PARTIAL = "partial", "Parcial"
        PAID = "paid", "Pago"
        OVERDUE = "overdue", "Atrasado"

    reference_month = models.DateField("mês de referência")
    customer_name = models.CharField("cliente", max_length=255)
    description = models.CharField("descrição", max_length=255)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name="billings", verbose_name="veículo")
    driver = models.ForeignKey(Driver, on_delete=models.PROTECT, related_name="billings", verbose_name="motorista")
    gross_amount = models.DecimalField("valor bruto", max_digits=12, decimal_places=2)
    discounts = models.DecimalField("descontos", max_digits=12, decimal_places=2, default=0)
    net_amount = models.DecimalField("valor líquido", max_digits=12, decimal_places=2)
    due_date = models.DateField("vencimento")
    payment_date = models.DateField("data de pagamento", null=True, blank=True)
    status = models.CharField("status", max_length=20, choices=Status.choices, default=Status.OPEN)
    notes = models.TextField("observações", blank=True)

    class Meta:
        verbose_name = "faturamento mensal"
        verbose_name_plural = "faturamentos mensais"
        ordering = ["-reference_month", "customer_name"]

    def __str__(self):
        return f"{self.customer_name} - {self.reference_month:%m/%Y}"


class Payroll(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Rascunho"
        APPROVED = "approved", "Aprovada"
        PAID = "paid", "Paga"

    reference_month = models.DateField("mês de referência")
    driver = models.ForeignKey(Driver, on_delete=models.PROTECT, related_name="payrolls", verbose_name="motorista")
    base_salary = models.DecimalField("salário base", max_digits=12, decimal_places=2)
    overtime_amount = models.DecimalField("hora extra", max_digits=12, decimal_places=2, default=0)
    travel_allowance = models.DecimalField("ajuda de custo", max_digits=12, decimal_places=2, default=0)
    deductions = models.DecimalField("descontos", max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField("valor total", max_digits=12, decimal_places=2)
    payment_date = models.DateField("data de pagamento", null=True, blank=True)
    status = models.CharField("status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    notes = models.TextField("observações", blank=True)

    class Meta:
        verbose_name = "folha de pagamento"
        verbose_name_plural = "folhas de pagamento"
        ordering = ["-reference_month", "driver__full_name"]

    def __str__(self):
        return f"{self.driver.full_name} - {self.reference_month:%m/%Y}"


class Fueling(TimeStampedModel):
    fuel_date = models.DateField("data do abastecimento")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name="fuelings", verbose_name="veículo")
    driver = models.ForeignKey(Driver, on_delete=models.PROTECT, related_name="fuelings", verbose_name="motorista")
    station_name = models.CharField("posto", max_length=255)
    quantity_liters = models.DecimalField("quantidade (L)", max_digits=10, decimal_places=2)
    price_per_liter = models.DecimalField("preço por litro", max_digits=10, decimal_places=3)
    total_amount = models.DecimalField("valor total", max_digits=12, decimal_places=2)
    odometer = models.PositiveIntegerField("hodômetro")
    receipt_number = models.CharField("número do comprovante", max_length=100, blank=True)
    notes = models.TextField("observações", blank=True)

    class Meta:
        verbose_name = "abastecimento"
        verbose_name_plural = "abastecimentos"
        ordering = ["-fuel_date"]

    def __str__(self):
        return f"{self.vehicle.plate} - {self.fuel_date:%d/%m/%Y}"


class Expense(TimeStampedModel):
    class Category(models.TextChoices):
        TOLL = "toll", "Pedágio"
        MAINTENANCE = "maintenance", "Manutenção"
        FOOD = "food", "Alimentação"
        LODGING = "lodging", "Hospedagem"
        TAX = "tax", "Imposto"
        OTHER = "other", "Outro"

    class Status(models.TextChoices):
        PENDING = "pending", "Pendente"
        PAID = "paid", "Pago"
        CANCELED = "canceled", "Cancelado"

    expense_date = models.DateField("data da despesa")
    category = models.CharField("categoria", max_length=20, choices=Category.choices, default=Category.OTHER)
    description = models.CharField("descrição", max_length=255)
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="expenses",
        verbose_name="veículo",
    )
    driver = models.ForeignKey(
        Driver,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="expenses",
        verbose_name="motorista",
    )
    amount = models.DecimalField("valor", max_digits=12, decimal_places=2)
    supplier_name = models.CharField("fornecedor", max_length=255, blank=True)
    status = models.CharField("status", max_length=20, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField("observações", blank=True)

    class Meta:
        verbose_name = "despesa"
        verbose_name_plural = "despesas"
        ordering = ["-expense_date"]

    def __str__(self):
        return f"{self.description} - R$ {self.amount}"


class ServiceOrder(TimeStampedModel):
    class Status(models.TextChoices):
        OPEN = "open", "Aberta"
        IN_PROGRESS = "in_progress", "Em andamento"
        COMPLETED = "completed", "Concluída"
        CANCELED = "canceled", "Cancelada"

    opened_at = models.DateField("data de abertura")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name="service_orders", verbose_name="veículo")
    description = models.CharField("descrição do serviço", max_length=255)
    workshop_name = models.CharField("oficina", max_length=255)
    estimated_cost = models.DecimalField("custo estimado", max_digits=12, decimal_places=2, default=0)
    final_cost = models.DecimalField("custo final", max_digits=12, decimal_places=2, default=0)
    status = models.CharField("status", max_length=20, choices=Status.choices, default=Status.OPEN)
    completion_date = models.DateField("data de conclusão", null=True, blank=True)
    notes = models.TextField("observações", blank=True)

    class Meta:
        verbose_name = "ordem de serviço"
        verbose_name_plural = "ordens de serviço"
        ordering = ["-opened_at"]

    def __str__(self):
        return f"OS {self.id or 'nova'} - {self.vehicle.plate}"


class SiloRental(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Ativo"
        FINISHED = "finished", "Encerrado"
        OVERDUE = "overdue", "Atrasado"

    customer_name = models.CharField("cliente", max_length=255)
    silo_identifier = models.CharField("identificação do silo", max_length=100)
    start_date = models.DateField("início")
    end_date = models.DateField("fim previsto")
    monthly_amount = models.DecimalField("valor mensal", max_digits=12, decimal_places=2)
    security_deposit = models.DecimalField("caução", max_digits=12, decimal_places=2, default=0)
    status = models.CharField("status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    contract_notes = models.TextField("observações contratuais", blank=True)

    class Meta:
        verbose_name = "aluguel de silo"
        verbose_name_plural = "aluguéis de silo"
        ordering = ["customer_name", "silo_identifier"]

    def __str__(self):
        return f"{self.customer_name} - {self.silo_identifier}"
