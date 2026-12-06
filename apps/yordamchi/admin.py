from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import SuhbatXabari


@admin.register(SuhbatXabari)
class SuhbatXabariAdmin(ModelAdmin):
    """Bot nima deb javob berayotganini kuzatish uchun (faqat o'qish)."""

    list_display = ['chat_id', 'rol', 'qisqa_matn', 'yaratilgan']
    list_filter = ['rol', 'yaratilgan']
    search_fields = ['chat_id', 'matn']
    readonly_fields = ['chat_id', 'rol', 'matn', 'yaratilgan']

    @admin.display(description="Matn")
    def qisqa_matn(self, obj):
        return obj.matn[:80]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
