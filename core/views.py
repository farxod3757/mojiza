from django.shortcuts import redirect


def index(request):
    """Bosh sahifa — login qilinmagan bo'lsa login sahifasiga, aks holda panelga yo'naltiradi."""
    if request.user.is_authenticated:
        return redirect("dashboard:redirect")
    return redirect("accounts:login")


def custom_404(request, exception=None):
    from django.shortcuts import render
    return render(request, "core/404.html", status=404)


def custom_500(request):
    from django.shortcuts import render
    return render(request, "core/500.html", status=500)
