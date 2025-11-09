
from web.models import *

def banner_slides(request):
    banners = TblBanner.objects.filter(
        status=True,
        image_type__name="SlideShow"
    ).distinct().order_by('-created_at')[:10]

    return {'banners': banners}  

def footer_banner(request):
    footers = TblBanner.objects.filter(
        status=True,
        image_type__name="Footer"
    ).distinct().order_by('-created_at')[:4]
    return {'footers': footers}


# def notification_context(request):
#     if request.user.is_authenticated:
#         notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:5]
#         unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
#     else:
#         notifications = []
#         unread_count = 0
#     return {
#         'notifications': notifications,
#         'notifications_unread_count': unread_count
#     }
    
def notification_context(request):
    notifications = []
    unread_count = 0
    profile_image = '/static/vendors/images/default.png'

    if request.user.is_authenticated:
        notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:5]
        unread_count = Notification.objects.filter(user=request.user, is_read=False).count()

        try:
            profile_image = request.user.profile.image.url
        except Exception:
            pass

    return {
        'notifications': notifications,
        'notifications_unread_count': unread_count,
        'profile_image': profile_image,
    }
