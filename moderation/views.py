from datetime import timedelta
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import User
from connections.models import ConnectionRequest
from messaging.models import Message
from notifications.models import notify
from opportunities.models import Opportunity
from startups.models import Startup
from .forms import ReportForm
from .models import Report


def staff_required(view):
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


@staff_required
def dashboard(request):
    today = timezone.localdate()
    start = today - timedelta(days=13)

    rows = (
        User.objects.filter(date_joined__date__gte=start)
        .annotate(day=TruncDate("date_joined"))
        .values("day")
        .annotate(n=Count("id"))
    )
    counts = {r["day"]: r["n"] for r in rows}
    series = [
        {"day": start + timedelta(days=i), "n": counts.get(start + timedelta(days=i), 0)}
        for i in range(14)
    ]
    peak = max(max(s["n"] for s in series), 1)
    for s in series:
        s["pct"] = int(s["n"] / peak * 100)

    sector_names = dict(Startup.SECTOR_CHOICES)
    sector_rows = Startup.objects.values("sector").annotate(n=Count("id")).order_by("-n")
    top = max([r["n"] for r in sector_rows] or [1])
    sectors = [
        {"label": sector_names.get(r["sector"], r["sector"]), "n": r["n"], "pct": int(r["n"] / top * 100)}
        for r in sector_rows
    ]

    stats = [
        ("Members", User.objects.count()),
        ("New this week", User.objects.filter(date_joined__gte=timezone.now() - timedelta(days=7)).count()),
        ("Startups", Startup.objects.count()),
        ("Active opportunities", Opportunity.objects.filter(is_open=True, is_hidden=False).count()),
        ("Connections made", ConnectionRequest.objects.filter(status=ConnectionRequest.ACCEPTED).count()),
        ("Messages sent", Message.objects.count()),
        ("Hidden listings", Startup.objects.filter(is_hidden=True).count()
                            + Opportunity.objects.filter(is_hidden=True).count()),
        ("Open reports", Report.objects.filter(status=Report.OPEN).count()),
    ]

    return render(request, "moderation/dashboard.html", {
        "stats": stats,
        "series": series,
        "sectors": sectors,
        "reports": Report.objects.filter(status=Report.OPEN).select_related(
            "reporter", "startup", "opportunity"
        ),
        "recent_users": User.objects.order_by("-date_joined")[:5],
    })


def _submit_report(request, field, obj):
    if obj.owner == request.user:
        messages.error(request, "You can't report your own listing.")
        return redirect(obj.get_absolute_url())
    if Report.objects.filter(reporter=request.user, status=Report.OPEN, **{field: obj}).exists():
        messages.info(request, "You've already reported this. Our team will review it.")
        return redirect(obj.get_absolute_url())

    if request.method == "POST":
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user
            setattr(report, field, obj)
            report.save()
            messages.success(request, "Thanks. Your report was sent to our moderators.")
            return redirect(obj.get_absolute_url())
    else:
        form = ReportForm()
    return render(request, "moderation/report_form.html", {"form": form, "obj": obj})


@login_required
def report_startup(request, pk):
    return _submit_report(request, "startup", get_object_or_404(Startup, pk=pk))


@login_required
def report_opportunity(request, pk):
    return _submit_report(request, "opportunity", get_object_or_404(Opportunity, pk=pk))


@staff_required
@require_POST
def report_action(request, pk):
    report = get_object_or_404(Report, pk=pk, status=Report.OPEN)
    action = request.POST.get("action")
    target = report.target

    if action == "hide" and target:
        target.is_hidden = True
        target.save(update_fields=["is_hidden"])
        Report.objects.filter(
            status=Report.OPEN, startup_id=report.startup_id, opportunity_id=report.opportunity_id
        ).update(status=Report.RESOLVED, handled_by=request.user)
        title = getattr(target, "name", None) or target.title
        notify(
            target.owner, request.user, "moderation",
            f'Your listing "{title}" was hidden by moderators after a report.',
            target.get_absolute_url(),
        )
        messages.success(request, "Listing hidden and the owner was notified.")
    elif action == "dismiss":
        report.status = Report.DISMISSED
        report.handled_by = request.user
        report.save()
        messages.info(request, "Report dismissed.")
    else:
        messages.error(request, "Unknown action.")
    return redirect("dashboard")
