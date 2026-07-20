from django.contrib import admin
from .models import PaymentSettings, Invoice, PaymentTransaction


@admin.register(PaymentSettings)
class PaymentSettingsAdmin(admin.ModelAdmin):
    list_display = ("default_monthly_amount", "updated_at")

    def has_add_permission(self, request):
        return not PaymentSettings.objects.exists()


class PaymentTransactionInline(admin.TabularInline):
    model = PaymentTransaction
    extra = 1
    readonly_fields = ("paid_at",)


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("child", "month", "total_amount", "paid_amount", "remaining_amount", "status_display")
    list_filter = ("month",)
    search_fields = ("child__first_name", "child__last_name")
    inlines = [PaymentTransactionInline]


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ("invoice", "amount", "received_by", "paid_at")
    search_fields = ("invoice__child__first_name", "invoice__child__last_name")
