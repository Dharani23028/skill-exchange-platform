from django.contrib import admin
from .models import Profile, ExchangeRequest, ChatMessage, Booking

admin.site.register(Profile)
admin.site.register(ExchangeRequest)
admin.site.register(ChatMessage)
admin.site.register(Booking)
