"""Context processors for global template variables."""
from django.utils import timezone
from .models import BookRequest


def notification_count(request):
    """Add notification count to all templates for authenticated users."""
    if not request.user.is_authenticated:
        return {'unread_notifications': 0, 'pending_requests_count': 0}
    
    # Count unread/approved requests for student
    unread_notifications = BookRequest.objects.filter(
        student=request.user,
        status__in=[BookRequest.Status.APPROVED, BookRequest.Status.DENIED]
    ).count()
    
    # For admin, count pending requests
    pending_requests_count = 0
    if request.user.is_staff:
        pending_requests_count = BookRequest.objects.filter(
            status=BookRequest.Status.PENDING
        ).count()
    
    return {
        'unread_notifications': unread_notifications,
        'pending_requests_count': pending_requests_count,
    }
