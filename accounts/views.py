from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.urls import is_valid_path
from django.utils import timezone

from events.models import Event

from .forms import LoginForm, SignupForm
from .models import User


def landing_view(request):
    featured_events = (
        Event.objects.filter(
            is_published=True,
            event_date__gte=timezone.localdate(),
        )
        .annotate(
            attendee_count=Count(
                "registrations",
                filter=Q(registrations__status="confirmed"),
            )
        )
        .order_by("-attendee_count", "?")[:3]
    )
    return render(request, "landing.html", {"featured_events": featured_events})


def redirect_after_auth(user):
    if user.is_staff:
        return redirect("admin:index")
    if user.role == "organizer":
        return redirect("events:dashboard")
    if user.role == "attendee":
        return redirect("events:browse")
    return redirect("landing")


def get_safe_next_url(request):
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and is_valid_path(next_url, urlconf=None):
        return next_url
    return None


def login_view(request):
    if request.user.is_authenticated:
        next_url = get_safe_next_url(request)
        if next_url:
            return redirect(next_url)
        return redirect_after_auth(request.user)

    form = LoginForm(request.POST or None)
    next_url = get_safe_next_url(request)

    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"].lower()
        password = form.cleaned_data["password"]

        try:
            user_record = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            user_record = None

        user = None
        if user_record:
            user = authenticate(
                request,
                username=user_record.username,
                password=password,
            )

        if user is not None:
            login(request, user)

            if form.cleaned_data["remember_me"]:
                request.session.set_expiry(1209600)
            else:
                request.session.set_expiry(0)

            messages.success(request, "You are now logged in.")
            if next_url:
                return redirect(next_url)
            return redirect_after_auth(user)

        form.add_error(None, "Invalid email or password.")

    return render(request, "accounts/login.html", {"login_form": form, "next_url": next_url})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect_after_auth(request.user)

    form = SignupForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account has been created.")
        return redirect_after_auth(user)

    return render(request, "accounts/signup.html", {"signup_form": form})


def logout_view(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    request.session.pop("ai_chat_history", None)
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("landing")


@login_required
def profile_update_view(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    first_name = request.POST.get("first_name", "").strip()
    last_name = request.POST.get("last_name", "").strip()
    email = request.POST.get("email", "").strip().lower()

    if not email:
        messages.error(request, "Email is required.")
        return redirect_after_auth(request.user)

    email_exists = User.objects.filter(email__iexact=email).exclude(pk=request.user.pk).exists()
    if email_exists:
        messages.error(request, "Another account already uses that email.")
        return redirect_after_auth(request.user)

    request.user.first_name = first_name
    request.user.last_name = last_name
    request.user.email = email
    request.user.username = email
    request.user.save()

    messages.success(request, "Your profile has been updated.")
    return redirect_after_auth(request.user)
