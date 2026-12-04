
from django.contrib import admin
from .models import ChatMessage, Conversation, Ticket


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "created_at", "updated_at")
    search_fields = ("title",)
    ordering = ("-updated_at",)


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "conversation", "created_at")
    search_fields = ("customer_name", "message")
    list_filter = ("created_at",)
    ordering = ("-created_at",)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer_name",
        "email",
        "subject",
        "status",
        "priority",
        "created_at",
    )

    list_filter = ("status", "priority", "created_at")
    search_fields = ("customer_name", "email", "subject")
    list_editable = ("status", "priority")
    ordering = ("-created_at",)
