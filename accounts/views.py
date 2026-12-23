from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import User, OTPVerification
from .forms import SignupForm, LoginForm


def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_verified = False
            user.is_active = True
            user.save()

            otp = OTPVerification.generate_otp()
            OTPVerification.objects.create(user=user, otp_code=otp)

            try:
                send_mail(
                    subject='Verify Your Email - Farmers Market',
                    message=f'Hello {user.first_name},\n\n'
                            f'Your OTP verification code is: {otp}\n\n'
                            f'This code is valid for 10 minutes.\n\n'
                            f'Thank you,\nFarmers Market Team',
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                messages.success(request, f'OTP sent to {user.email}. Please verify.')
                request.session['verify_user_id'] = user.id
                return redirect('accounts:verify_otp')
            except Exception as e:
                messages.error(request, f'Failed to send OTP: {e}')
                user.delete()
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = SignupForm()

    return render(request, 'accounts/signup.html', {'form': form})


def verify_otp_view(request):
    user_id = request.session.get('verify_user_id')
    if not user_id:
        messages.error(request, 'No pending verification.')
        return redirect('accounts:signup')

    try:
        user = User.objects.get(id=user_id)
        otp_obj = user.otp
    except (User.DoesNotExist, OTPVerification.DoesNotExist):
        return redirect('accounts:signup')

    if request.method == 'POST':
        entered_otp = request.POST.get('otp', '').strip()

        if not otp_obj.is_valid():
            messages.error(request, 'OTP expired. Please sign up again.')
            user.delete()
            return redirect('accounts:signup')

        if entered_otp == otp_obj.otp_code:
            otp_obj.is_used = True
            otp_obj.save()
            user.is_verified = True
            user.save()
            messages.success(request, 'Email verified! You can now log in.')
            return redirect('accounts:login')
        else:
            messages.error(request, 'Invalid OTP. Please try again.')

    return render(request, 'accounts/verify_otp.html', {'email': user.email})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('products:home')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')

            if user.role == 'farmer':
                return redirect('products:farmer_dashboard')
            elif user.role == 'seller':
                return redirect('products:seller_dashboard')
            elif user.role == 'manager' or user.is_superuser:
                return redirect('products:manager_dashboard')
            else:
                return redirect('products:home')
        else:
            for error in form.non_field_errors():
                messages.error(request, error)
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


@login_required
def resend_otp(request):
    user = request.user
    if user.is_verified:
        messages.info(request, 'Your account is already verified.')
        return redirect('products:home')

    otp_obj, created = OTPVerification.objects.get_or_create(user=user)
    otp = OTPVerification.generate_otp()
    otp_obj.otp_code = otp
    otp_obj.created_at = timezone.now()
    otp_obj.is_used = False
    otp_obj.save()

    send_mail(
        subject='Your New OTP - Farmers Market',
        message=f'Your new OTP is: {otp}',
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[user.email],
    )
    messages.success(request, 'New OTP sent!')
    return redirect('accounts:verify_otp')