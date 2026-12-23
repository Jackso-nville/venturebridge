from .models import ConnectionRequest


def pending_requests(request):
    if request.user.is_authenticated:
        count = ConnectionRequest.objects.filter(
            receiver=request.user, status=ConnectionRequest.PENDING
        ).count()
        return {"pending_requests": count}
    return {}
