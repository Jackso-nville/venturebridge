from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from connections.models import connection_state
from startups.models import Startup
from .forms import OpportunityForm
from .models import Opportunity


def opportunity_list(request):
    items = Opportunity.objects.filter(is_hidden=False).select_related("owner", "startup")

    q = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "")
    sector = request.GET.get("sector", "")
    status = request.GET.get("status", "")

    if q:
        items = items.filter(
            Q(title__icontains=q) | Q(description__icontains=q) | Q(location__icontains=q)
        )
    if kind:
        items = items.filter(kind=kind)
    if sector:
        items = items.filter(sector=sector)
    if status != "all":
        today = timezone.localdate()
        items = items.filter(is_open=True).filter(
            Q(deadline__isnull=True) | Q(deadline__gte=today)
        )

    page = Paginator(items, 9).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "opportunities/opportunity_list.html", {
        "page": page,
        "q": q,
        "kind": kind,
        "sector": sector,
        "status": status,
        "kinds": Opportunity.KIND_CHOICES,
        "sectors": Startup.SECTOR_CHOICES,
        "querystring": params.urlencode(),
    })


def opportunity_detail(request, pk):
    opp = get_object_or_404(Opportunity.objects.select_related("owner", "startup"), pk=pk)
    if opp.is_hidden and not (request.user == opp.owner or request.user.is_staff):
        raise Http404
    return render(request, "opportunities/opportunity_detail.html", {
        "opp": opp,
        "state": connection_state(request.user, opp.owner),
    })


@login_required
def opportunity_create(request):
    if request.method == "POST":
        form = OpportunityForm(request.POST, user=request.user)
        if form.is_valid():
            opp = form.save(commit=False)
            opp.owner = request.user
            opp.save()
            messages.success(request, "Your opportunity is now published.")
            return redirect("opportunity_detail", pk=opp.pk)
    else:
        form = OpportunityForm(user=request.user)
    return render(request, "opportunities/opportunity_form.html", {
        "form": form, "title": "Post an opportunity",
    })


@login_required
def opportunity_edit(request, pk):
    opp = get_object_or_404(Opportunity, pk=pk)
    if opp.owner != request.user:
        raise PermissionDenied
    if request.method == "POST":
        form = OpportunityForm(request.POST, instance=opp, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Opportunity updated.")
            return redirect("opportunity_detail", pk=opp.pk)
    else:
        form = OpportunityForm(instance=opp, user=request.user)
    return render(request, "opportunities/opportunity_form.html", {
        "form": form, "title": "Edit opportunity",
    })


@login_required
def opportunity_delete(request, pk):
    opp = get_object_or_404(Opportunity, pk=pk)
    if opp.owner != request.user:
        raise PermissionDenied
    if request.method == "POST":
        opp.delete()
        messages.success(request, "Opportunity deleted.")
        return redirect("opportunity_list")
    return render(request, "opportunities/opportunity_confirm_delete.html", {"opp": opp})
