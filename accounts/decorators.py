from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def organizer_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role == "organizer":
            return view_func(request, *args, **kwargs)

        messages.error(request, "You need an organiser account to access that page.")
        if request.user.role == "attendee":
            return redirect("events:browse")
        if request.user.is_staff:
            return redirect("admin:index")
        return redirect("landing")

    return wrapper


def attendee_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role == "attendee":
            return view_func(request, *args, **kwargs)

        messages.error(request, "You need an attendee account to access that page.")
        if request.user.role == "organizer":
            return redirect("events:dashboard")
        if request.user.is_staff:
            return redirect("admin:index")
        return redirect("landing")

    return wrapper
