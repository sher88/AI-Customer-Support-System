
import re

from django.shortcuts import render
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET

from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAdminUser

from .models import ChatMessage, Conversation, Ticket
from .serializers import (
    ChatMessageSerializer,
    ConversationSerializer,
    TicketSerializer,
)
from .ai_service import generate_response


@ensure_csrf_cookie
def home(request):
    return render(request, "chat/index.html")


@ensure_csrf_cookie
def ticket_page(request):
    return render(request, "chat/ticket.html")


def track_ticket_page(request):
    return render(request, "chat/track_ticket.html")


def make_conversation_title(message):
    text = " ".join(message.strip().split())
    first_sentence = re.split(r"[.!?\n]", text, maxsplit=1)[0]
    words = first_sentence.split()
    title = " ".join(words[:6])

    if len(title) > 40:
        title = title[:37].rsplit(" ", 1)[0] + "..."
    elif len(words) > 6:
        title += "..."

    return title or "New Chat"


class ConversationViewSet(viewsets.ModelViewSet):
    queryset = Conversation.objects.all().order_by("-updated_at")
    serializer_class = ConversationSerializer


class ChatMessageViewSet(viewsets.ModelViewSet):
    queryset = ChatMessage.objects.all().order_by("-created_at")
    serializer_class = ChatMessageSerializer

    def perform_create(self, serializer):
        customer_message = serializer.validated_data["message"]
        conversation = serializer.validated_data.get("conversation")

        if conversation:
            conversation.updated_at = timezone.now()
            conversation.save(update_fields=["updated_at"])
        else:
            conversation = Conversation.objects.create(
                title=make_conversation_title(customer_message)
            )

        ai_response = generate_response(customer_message)

        serializer.save(
            conversation=conversation,
            response=ai_response
        )


class TicketViewSet(viewsets.ModelViewSet):
    queryset = Ticket.objects.all().order_by("-created_at")
    serializer_class = TicketSerializer

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]

        return [IsAdminUser()]


@require_GET
def track_ticket(request):
    ticket_id = request.GET.get("ticket_id", "").strip()
    email = request.GET.get("email", "").strip()

    if not ticket_id or not email:
        return JsonResponse(
            {"error": "Ticket ID and email are required."},
            status=400
        )

    try:
        ticket = Ticket.objects.get(
            id=ticket_id,
            email__iexact=email
        )
    except (Ticket.DoesNotExist, ValueError):
        return JsonResponse(
            {"error": "No matching ticket found."},
            status=404
        )

    return JsonResponse({
        "ticket_id": ticket.id,
        "subject": ticket.subject,
        "status": ticket.get_status_display(),
        "priority": ticket.get_priority_display(),
        "created_at": ticket.created_at.strftime("%d-%m-%Y %I:%M %p")
    })
