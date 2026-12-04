
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    ChatMessageViewSet,
    ConversationViewSet,
    TicketViewSet,
    track_ticket,
)

router = DefaultRouter()

router.register("messages", ChatMessageViewSet)
router.register("conversations", ConversationViewSet)
router.register("tickets", TicketViewSet)

urlpatterns = [
    path("track-ticket/", track_ticket, name="track_ticket"),
    path("", include(router.urls)),
]
