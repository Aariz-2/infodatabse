from django.contrib import admin # type: ignore
from django.utils.html import format_html # type: ignore
from .models import Register, LoginLog, UserMedia, ProfileChangeRequest


@admin.register(UserMedia)
class UserMediaAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "preview", "uploaded_at")

    def preview(self, obj):
        if obj.is_video:
            return "Video"
        return format_html('<img src="{}" style="height:60px;border-radius:6px;">', obj.file.url)

    preview.short_description = "Preview"


admin.site.register(Register)
admin.site.register(LoginLog)
admin.site.register(ProfileChangeRequest)