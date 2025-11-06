from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.views import View
from django.contrib import messages
from .models import Profile


class SignupView(View):
    """User registration with role selection"""
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('event_list')
        return render(request, 'accounts/signup.html')
    
    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        role = request.POST.get('role')
        
        # Basic validation
        if not all([username, password, password2, role]):
            messages.error(request, 'All fields are required.')
            return render(request, 'accounts/signup.html')
        
        if password != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/signup.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'accounts/signup.html')
        
        if role not in ['ORGANIZER', 'ATTENDEE']:
            messages.error(request, 'Invalid role selected.')
            return render(request, 'accounts/signup.html')
        
        # Create user + profile, then log them in
        user = User.objects.create_user(username=username, password=password)
        Profile.objects.create(user=user, role=role)
        login(request, user)
        messages.success(request, f'Welcome {username}! Your account has been created.')
        return redirect('event_list')


class LoginView(View):
    """User login"""
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('event_list')
        return render(request, 'accounts/login.html')
    
    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            next_url = request.GET.get('next', 'event_list')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
            return render(request, 'accounts/login.html')


class LogoutView(View):
    """User logout"""
    
    def get(self, request):
        logout(request)
        messages.success(request, 'You have been logged out successfully.')
        return redirect('login')
