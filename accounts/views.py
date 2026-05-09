from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.template.loader import render_to_string
from django.urls import reverse
from .forms import RegisterForm, EmailAuthenticationForm, ProfileUpdateForm, PasswordChangeForm, ForgotPasswordForm, SetNewPasswordForm
from .models import PasswordResetToken


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            if user.is_staff:
                return redirect('tickets:all_tickets')
            else:
                return redirect('chatbot:chat')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = EmailAuthenticationForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data.get('user')
            login(request, user)
            if user.is_staff:
                return redirect('chatbot:performance_analytics')
            else:
                return redirect('chatbot:chat')
    else:
        form = EmailAuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('accounts:login')


@login_required
def profile_view(request):
    if request.method == 'POST':
        # Handle profile update
        if 'update_profile' in request.POST:
            profile_form = ProfileUpdateForm(request.POST, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('profile')
        
        # Handle password change
        elif 'change_password' in request.POST:
            password_form = PasswordChangeForm(request.user, request.POST)
            if password_form.is_valid():
                password_form.save()
                messages.success(request, 'Password changed successfully!')
                return redirect('profile')
    else:
        profile_form = ProfileUpdateForm(instance=request.user)
        password_form = PasswordChangeForm(request.user)
    
    return render(request, 'accounts/profile.html', {
        'profile_form': profile_form,
        'password_form': password_form
    })


@login_required
def dashboard(request):
    # redirect to chatbot or tickets view depending on user or simple dashboard
    return render(request, 'dashboard.html')


def forgot_password(request):
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = User.objects.get(email=email)
            
            # Generate password reset token
            reset_token = PasswordResetToken.generate_token(user)
            
            # Create reset URL
            reset_url = request.build_absolute_uri(
                reverse('accounts:set_password', kwargs={'token': str(reset_token.token)})
            )
            
            # Send password reset email
            html_message = render_to_string('emails/password_reset.html', {
                'user': user,
                'reset_token': reset_token,
                'reset_url': reset_url,
            })
            
            from django.core.mail import send_mail
            send_mail(
                'Password Reset Request - IT Support System',
                f'A password reset link has been sent to your email. This link will expire in 5 minutes.',
                None,
                [user.email],
                html_message=html_message,
                fail_silently=True,
            )
            
            messages.success(request, 'Password reset link has been sent to your email. Please check your inbox.')
            return redirect('accounts:login')
    else:
        form = ForgotPasswordForm()
    
    return render(request, 'accounts/forgot_password.html', {'form': form})


def set_password(request, token):
    # Validate the token
    reset_token = PasswordResetToken.validate_token(token)
    
    if not reset_token:
        messages.error(request, 'This password reset link is invalid or has expired. Please request a new one.')
        return redirect('accounts:forgot_password')
    
    if request.method == 'POST':
        form = SetNewPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password']
            
            # Set the new password
            reset_token.user.set_password(new_password)
            reset_token.user.save()
            
            # Mark the token as used
            reset_token.is_used = True
            reset_token.save()
            
            messages.success(request, 'Your password has been reset successfully. You can now login with your new password.')
            return redirect('accounts:login')
    else:
        form = SetNewPasswordForm()
    
    return render(request, 'accounts/set_password.html', {
        'form': form,
        'token': token,
        'reset_token': reset_token
    })
