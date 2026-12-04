
from django.contrib import admin
from django.urls import path, include

from chat.views import home, ticket_page, track_ticket_page

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('chat.urls')),
    path('tickets/', ticket_page, name='ticket_page'),
    path('track-ticket/', track_ticket_page, name='track_ticket_page'),
    path('', home, name='home'),
]
