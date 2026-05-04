from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Subscription, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("EventNow", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("EventNow", {"fields": ("email", "role")}),
    )
    list_display = ("username", "email", "role", "is_staff", "is_superuser")
    list_filter = ("role", "is_staff", "is_superuser", "is_active")
    search_fields = ("username", "email", "first_name", "last_name")


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "status", "created_at", "updated_at")
    list_filter = ("status", "created_at", "updated_at")
    search_fields = (
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name",
        "notes",
    )
    readonly_fields = ("created_at", "updated_at")
    list_per_page = 25
    actions = ("archive_subscriptions",)

    def has_delete_permission(self, request, obj=None):
        return False

    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop("delete_selected", None)
        return actions

    @admin.action(description="Archive selected subscriptions")
    def archive_subscriptions(self, request, queryset):
        queryset.update(status=Subscription.STATUS_ARCHIVED)
