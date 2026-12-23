from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from .forms import StartupForm
from .models import Startup


def home(request):
    featured = Startup.objects.filter(is_hidden=False).select_related("owner")[:3]
    return render(request, "home.html", {"featured": featured})


def startup_list(request):
    startups = Startup.objects.filter(is_hidden=False).select_related("owner")

    q = request.GET.get("q", "").strip()
    sector = request.GET.get("sector", "")
    stage = request.GET.get("stage", "")

    if q:
        startups = startups.filter(
            Q(name__icontains=q) | Q(tagline__icontains=q) | Q(description__icontains=q)
        )
    if sector:
        startups = startups.filter(sector=sector)
    if stage:
        startups = startups.filter(stage=stage)

    page = Paginator(startups, 9).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "startups/startup_list.html", {
        "page": page,
        "q": q,
        "sector": sector,
        "stage": stage,
        "sectors": Startup.SECTOR_CHOICES,
        "stages": Startup.STAGE_CHOICES,
        "querystring": params.urlencode(),
    })


def startup_detail(request, pk):
    startup = get_object_or_404(Startup, pk=pk)
    if startup.is_hidden and not (request.user == startup.owner or request.user.is_staff):
        raise Http404
    return render(request, "startups/startup_detail.html", {"startup": startup})


@login_required
def startup_create(request):
    if request.method == "POST":
        form = StartupForm(request.POST, request.FILES)
        if form.is_valid():
            startup = form.save(commit=False)
            startup.owner = request.user
            startup.save()
            messages.success(request, f"{startup.name} is now live on VentureBridge.")
            return redirect("startup_detail", pk=startup.pk)
    else:
        form = StartupForm()
    return render(request, "startups/startup_form.html", {"form": form, "title": "Add your startup"})


@login_required
def startup_edit(request, pk):
    startup = get_object_or_404(Startup, pk=pk)
    if startup.owner != request.user:
        raise PermissionDenied
    if request.method == "POST":
        form = StartupForm(request.POST, request.FILES, instance=startup)
        if form.is_valid():
            form.save()
            messages.success(request, "Startup updated.")
            return redirect("startup_detail", pk=startup.pk)
    else:
        form = StartupForm(instance=startup)
    return render(request, "startups/startup_form.html", {"form": form, "title": "Edit startup"})


@login_required
def startup_delete(request, pk):
    startup = get_object_or_404(Startup, pk=pk)
    if startup.owner != request.user:
        raise PermissionDenied
    if request.method == "POST":
        name = startup.name
        startup.delete()
        messages.success(request, f"{name} was deleted.")
        return redirect("profile", username=request.user.username)
    return render(request, "startups/startup_confirm_delete.html", {"startup": startup})
