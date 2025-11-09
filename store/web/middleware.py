from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden

# class DashboardAccessMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response

#     def __call__(self, request):
#         if request.path.startswith('/dashboard/') and request.user.is_authenticated:
#             if not request.user.groups.filter(name='Admin').exists():
#                 return HttpResponseForbidden("⛔ You are not authorized to access the dashboard.")
#         return self.get_response(request)

class DashboardAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/dashboard/') and request.user.is_authenticated:
            if not request.user.groups.filter(name='Admin').exists():
                return render(request, 'frontend/pages/unauthorized.html', status=403)
        return self.get_response(request)
