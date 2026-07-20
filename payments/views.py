import logging
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.mixins import role_required
from accounts.models import User
from .forms import InvoiceCreateForm, PaymentTransactionForm, PaymentSettingsForm
from .models import Invoice, PaymentSettings

logger = logging.getLogger("mojiza")


@role_required(User.Role.ADMIN)
def admin_invoice_list(request):
    items = Invoice.objects.select_related("child").all()
    month = request.GET.get("month")
    if month:
        items = items.filter(month=month)
    return render(request, "payments/admin_invoice_list.html", {
        "items": items, "active_menu": "payments", "settings_obj": PaymentSettings.get_solo(),
    })


@role_required(User.Role.ADMIN)
def admin_invoice_create(request):
    settings_obj = PaymentSettings.get_solo()
    if request.method == "POST":
        form = InvoiceCreateForm(request.POST)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.created_by = request.user
            invoice.save()
            logger.info("Yangi to'lov hisobi yaratildi: %s -> %s (%s)", request.user.username, invoice.child, invoice.month)
            messages.success(request, "To'lov hisobi yaratildi!")
            return redirect("payments:admin_invoice_detail", pk=invoice.pk)
    else:
        form = InvoiceCreateForm(initial={"total_amount": settings_obj.default_monthly_amount})
    return render(request, "payments/admin_invoice_form.html", {
        "form": form, "active_menu": "payments",
    })


@role_required(User.Role.ADMIN)
def admin_invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if request.method == "POST":
        form = PaymentTransactionForm(request.POST)
        if form.is_valid():
            txn = form.save(commit=False)
            txn.invoice = invoice
            txn.received_by = request.user
            txn.save()
            logger.info("To'lov qabul qilindi: %s -> %s (%s)", request.user.username, invoice.child, txn.amount)
            messages.success(request, "To'lov muvaffaqiyatli qabul qilindi!")
            return redirect("payments:admin_invoice_detail", pk=invoice.pk)
    else:
        form = PaymentTransactionForm()
    return render(request, "payments/admin_invoice_detail.html", {
        "invoice": invoice, "form": form, "active_menu": "payments",
    })


@role_required(User.Role.ADMIN)
def admin_payment_settings(request):
    settings_obj = PaymentSettings.get_solo()
    if request.method == "POST":
        form = PaymentSettingsForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Standart oylik to'lov narxi yangilandi!")
            return redirect("payments:admin_invoice_list")
    else:
        form = PaymentSettingsForm(instance=settings_obj)
    return render(request, "payments/admin_payment_settings.html", {
        "form": form, "active_menu": "payments",
    })


@role_required(User.Role.PARENT)
def parent_invoice_list(request):
    """Ota-ona faqat o'z farzandining to'lovlarini ko'radi."""
    items = Invoice.objects.filter(child__parent=request.user).select_related("child")
    return render(request, "payments/parent_invoice_list.html", {
        "items": items, "active_menu": "payments",
    })
