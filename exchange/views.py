from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

import json

from .forms import (BookingForm, ChatMessageForm, FeedbackForm, LoginForm,
                    ProfileForm, RequestForm, SignupForm)
from .models import Booking, ChatMessage, ExchangeRequest, Profile, VideoSignal

def home(request):
    if request.user.is_authenticated:
        profile, _ = Profile.objects.get_or_create(user=request.user)
        incoming = ExchangeRequest.objects.filter(to_user=request.user).order_by('-created_at')[:5]
        bookings = Booking.objects.filter(
            Q(exchange_request__to_user=request.user) | Q(exchange_request__from_user=request.user)
        ).order_by('-created_at')[:5]
        return render(request, 'exchange/home.html', {
            'profile': profile,
            'incoming': incoming,
            'bookings': bookings,
        })
    return render(request, 'exchange/home.html')

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Account created successfully. Please log in.')
        return redirect('login')
    return render(request, 'exchange/signup.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        username = form.cleaned_data['username']
        password = form.cleaned_data['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'exchange/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, 'exchange/profile.html', {'profile': profile})

@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('profile')
    return render(request, 'exchange/edit_profile.html', {'form': form})

@login_required
def search_users(request):
    query = request.GET.get('q', '').strip()
    results = []
    if query:
        results = Profile.objects.filter(
            Q(offered_skills__icontains=query) | Q(wanted_skills__icontains=query)
        ).exclude(user=request.user)
    return render(request, 'exchange/search.html', {'results': results, 'query': query})

@login_required
def user_detail(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    target_profile, _ = Profile.objects.get_or_create(user=target_user)
    existing_request = ExchangeRequest.objects.filter(from_user=request.user, to_user=target_user).first()
    form = RequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid() and target_user != request.user:
        if existing_request:
            messages.warning(request, 'You already sent a request to this user.')
        else:
            exchange = form.save(commit=False)
            exchange.from_user = request.user
            exchange.to_user = target_user
            exchange.save()
            messages.success(request, 'Exchange request sent.')
            return redirect('requests')
    return render(request, 'exchange/user_detail.html', {
        'target_profile': target_profile,
        'existing_request': existing_request,
        'form': form,
    })

@login_required
def requests_view(request):
    incoming = ExchangeRequest.objects.filter(to_user=request.user).order_by('-created_at')
    outgoing = ExchangeRequest.objects.filter(from_user=request.user).order_by('-created_at')
    return render(request, 'exchange/requests.html', {
        'incoming': incoming,
        'outgoing': outgoing,
    })

@login_required
def send_request(request, user_id):
    to_user = get_object_or_404(User, id=user_id)
    if to_user == request.user:
        return redirect('search')
    existing = ExchangeRequest.objects.filter(from_user=request.user, to_user=to_user).exists()
    if not existing:
        ExchangeRequest.objects.create(from_user=request.user, to_user=to_user)
        messages.success(request, 'Request sent successfully.')
    else:
        messages.warning(request, 'A request already exists.')
    return redirect('user_detail', user_id=user_id)

@login_required
def accept_request(request, request_id):
    exchange = get_object_or_404(ExchangeRequest, id=request_id, to_user=request.user)
    exchange.status = ExchangeRequest.STATUS_ACCEPTED
    exchange.save()
    messages.success(request, 'Request accepted. You can now chat and book a session.')
    return redirect('requests')

@login_required
def reject_request(request, request_id):
    exchange = get_object_or_404(ExchangeRequest, id=request_id, to_user=request.user)
    exchange.status = ExchangeRequest.STATUS_REJECTED
    exchange.save()
    messages.success(request, 'Request rejected.')
    return redirect('requests')

@login_required
def chat_view(request, request_id):
    exchange = get_object_or_404(ExchangeRequest, id=request_id)
    if request.user not in [exchange.from_user, exchange.to_user] or exchange.status != ExchangeRequest.STATUS_ACCEPTED:
        return redirect('home')
    messages_qs = exchange.messages.all()
    form = ChatMessageForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        chat_message = form.save(commit=False)
        chat_message.exchange_request = exchange
        chat_message.sender = request.user
        chat_message.save()
        return redirect('chat', request_id=request_id)
    return render(request, 'exchange/chat.html', {
        'exchange': exchange,
        'messages': messages_qs,
        'form': form,
    })

@login_required
def video_call(request, request_id):
    exchange = get_object_or_404(ExchangeRequest, id=request_id)
    if request.user not in [exchange.from_user, exchange.to_user] or exchange.status != ExchangeRequest.STATUS_ACCEPTED:
        return redirect('home')
    return render(request, 'exchange/video_call.html', {
        'exchange': exchange,
    })

@login_required
def video_signal(request, request_id):
    exchange = get_object_or_404(ExchangeRequest, id=request_id)
    if request.user not in [exchange.from_user, exchange.to_user] or exchange.status != ExchangeRequest.STATUS_ACCEPTED:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            signal_type = data.get('signal_type')
            payload = data.get('payload')
            if signal_type not in ['offer', 'answer', 'ice'] or not payload:
                raise ValueError('Invalid signal')
        except (ValueError, json.JSONDecodeError):
            return JsonResponse({'error': 'Invalid request'}, status=400)

        VideoSignal.objects.create(
            exchange_request=exchange,
            sender=request.user,
            signal_type=signal_type,
            payload=json.dumps(payload),
        )
        return JsonResponse({'status': 'ok'})

    since_id = request.GET.get('since_id')
    signals = VideoSignal.objects.filter(exchange_request=exchange)
    if since_id:
        try:
            since_id = int(since_id)
            signals = signals.filter(id__gt=since_id)
        except ValueError:
            pass

    payload = [
        {
            'id': signal.id,
            'signal_type': signal.signal_type,
            'sender_id': signal.sender.id,
            'payload': json.loads(signal.payload),
            'created_at': signal.created_at.isoformat(),
        }
        for signal in signals
    ]
    return JsonResponse({'signals': payload})

@login_required
def booking_view(request, request_id):
    exchange = get_object_or_404(ExchangeRequest, id=request_id)
    if request.user not in [exchange.from_user, exchange.to_user] or exchange.status != ExchangeRequest.STATUS_ACCEPTED:
        return redirect('home')
    booking = getattr(exchange, 'booking', None)
    form = BookingForm(request.POST or None, instance=booking)
    if request.method == 'POST' and form.is_valid():
        booking = form.save(commit=False)
        booking.exchange_request = exchange
        if booking.pk is None:
            booking.status = Booking.STATUS_PENDING
        booking.save()
        messages.success(request, 'Booking saved. Waiting for confirmation.')
        return redirect('booking', request_id=request_id)
    return render(request, 'exchange/booking.html', {
        'exchange': exchange,
        'booking': booking,
        'form': form,
    })

def get_badge_info(hours):
    if hours >= 40:
        return 'Platinum Mentor', 120 + (hours - 40) * 4, 40, 'Earn 4 extra credits per hour after hitting Platinum'
    if hours >= 30:
        return 'Gold Mentor', 80 + (hours - 30) * 3, 40, 'Reach 40 hours for Platinum and even bigger rewards'
    if hours >= 20:
        return 'Silver+ Mentor', 50 + (hours - 20) * 2, 30, 'Reach 30 hours for Gold and 80 credits'
    if hours >= 10:
        return 'Silver Mentor', 20 + (hours - 10) * 1, 20, 'Reach 20 hours for Silver+ and 50 credits'
    if hours >= 5:
        return 'Bronze Mentor', 5 + (hours - 5) * 1, 10, 'Reach 10 hours for Silver and 20 credits'
    return 'Newbie Mentor', hours * 1, 5, 'Teach 10 hours to unlock Silver and 20 credits'

@login_required
def credits_view(request):
    completed_bookings = Booking.objects.filter(
        exchange_request__to_user=request.user,
        status=Booking.STATUS_COMPLETED,
    )
    total_hours = sum(booking.hours for booking in completed_bookings)
    badge, credits, next_threshold, next_message = get_badge_info(total_hours)
    return render(request, 'exchange/credits.html', {
        'total_hours': total_hours,
        'badge': badge,
        'credits': credits,
        'completed_bookings': completed_bookings,
        'next_threshold': next_threshold,
        'next_message': next_message,
    })

@login_required
def complete_session(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if request.user not in [booking.exchange_request.from_user, booking.exchange_request.to_user]:
        return redirect('home')
    form = FeedbackForm(request.POST or None, instance=booking)
    if request.method == 'POST' and form.is_valid():
        booking = form.save(commit=False)
        booking.status = Booking.STATUS_COMPLETED
        booking.save()
        messages.success(request, 'Feedback submitted. Thanks for completing the session.')
        return redirect('booking', request_id=booking.exchange_request.id)
    return render(request, 'exchange/complete_session.html', {
        'booking': booking,
        'form': form,
    })
