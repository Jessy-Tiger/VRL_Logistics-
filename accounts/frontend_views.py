from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


def landing(request):
    """Landing page"""
    return render(request, 'landing.html')


def login_view(request):
    """Login page"""
    # If user is already logged in via JWT, redirect to dashboard
    if request.user.is_authenticated:
        role = request.user.role
        if role == 'admin':
            return redirect('admin_dashboard')
        elif role == 'customer':
            return redirect('customer_dashboard')
        elif role == 'driver':
            return redirect('driver_dashboard')
    return render(request, 'auth/login.html')


def register_view(request):
    """Register page"""
    # If user is already logged in, redirect to dashboard
    if request.user.is_authenticated:
        role = request.user.role
        if role == 'admin':
            return redirect('admin_dashboard')
        elif role == 'customer':
            return redirect('customer_dashboard')
        elif role == 'driver':
            return redirect('driver_dashboard')
    return render(request, 'auth/register.html')


@login_required(login_url='/login/')
def customer_dashboard(request):
    """Customer dashboard"""
    if request.user.role != 'customer':
        return render(request, '404.html', status=403)
    return render(request, 'customer/dashboard.html')


@login_required(login_url='/login/')
def admin_dashboard(request):
    """Admin dashboard"""
    if request.user.role != 'admin':
        return render(request, '404.html', status=403)
    return render(request, 'admin/dashboard.html')


@login_required(login_url='/login/')
def driver_dashboard(request):
    """Driver dashboard"""
    if request.user.role != 'driver':
        return render(request, '404.html', status=403)
    return render(request, 'driver/dashboard.html')
