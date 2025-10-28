from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, get_user_model
from django.contrib import messages
from .forms import SignupForm, LoginForm
from .models import OTP
from twilio.rest import Client

User = get_user_model()

# ---------- HELPER: send OTP via Twilio ------------
def send_otp(phone_number, code):
    account_sid = 'YOUR_TWILIO_SID'       # yahan apna SID daalo
    auth_token = 'YOUR_TWILIO_AUTH_TOKEN' # yahan apna Auth Token daalo
    client = Client(account_sid, auth_token)

    message = client.messages.create(
        body=f"Your OTP is {code}",
        from_='+1XXXXXXXXXX',  # apna Twilio phone number
        to=phone_number
    )
    print(f"OTP sent to {phone_number}")  # optional, logs ke liye

# ---------------- HOME -----------------
def home(request):
    return render(request, 'accounts/home.html')

# ---------------- SIGNUP -----------------
def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # OTP verify hone tak inactive
            user.save()

            otp_code = OTP.generate_otp(user.phone_number)
            send_otp(user.phone_number, otp_code)

            request.session['pending_phone'] = user.phone_number
            messages.info(request, f'OTP sent to {user.phone_number}')
            return redirect('accounts:verify_otp')
    else:
        form = SignupForm()
    return render(request, 'accounts/signup.html', {'form': form})

# ---------------- VERIFY OTP -----------------
def verify_otp_view(request):
    phone = request.session.get('pending_phone')
    if not phone:
        return redirect('accounts:signup')

    if request.method == 'POST':
        otp_input = request.POST.get('otp')
        try:
            otp_obj = OTP.objects.get(phone_number=phone, code=otp_input)
        except OTP.DoesNotExist:
            messages.error(request, 'Invalid OTP.')
            return redirect('accounts:verify_otp')

        if otp_obj.is_valid():
            user = User.objects.get(phone_number=phone)
            user.is_active = True
            user.save()
            otp_obj.delete()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, 'Phone verified successfully!')
            del request.session['pending_phone']
            return redirect('home')
        else:
            messages.error(request, 'OTP expired.')
    return render(request, 'accounts/verify_otp.html', {'phone': phone})

# ---------------- LOGIN (OTP based) -----------------
def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data['phone_number']

            try:
                user = User.objects.get(phone_number=phone)
            except User.DoesNotExist:
                messages.error(request, 'Phone number not found.')
                return redirect('accounts:login')

            if not user.is_active:
                messages.warning(request, 'Account not verified yet.')
                return redirect('accounts:login')

            otp_code = OTP.generate_otp(phone)
            send_otp(phone, otp_code)
            request.session['login_phone'] = phone
            messages.info(request, 'OTP sent for login.')
            return redirect('accounts:login_otp_verify')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})

# ---------------- LOGIN OTP VERIFY -----------------
def login_otp_verify(request):
    phone = request.session.get('login_phone')
    if not phone:
        return redirect('accounts:login')

    if request.method == 'POST':
        otp_input = request.POST.get('otp')
        try:
            otp_obj = OTP.objects.get(phone_number=phone, code=otp_input)
        except OTP.DoesNotExist:
            messages.error(request, 'Invalid OTP.')
            return redirect('accounts:login_otp_verify')

        if otp_obj.is_valid():
            user = User.objects.get(phone_number=phone)
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            otp_obj.delete()
            del request.session['login_phone']
            messages.success(request, 'Logged in successfully.')
            return redirect('home')
        else:
            messages.error(request, 'OTP expired.')
    return render(request, 'accounts/login_otp_verify.html', {'phone': phone})

# ---------------- LOGOUT -----------------
def logout_view(request):
    logout(request)
    messages.info(request, 'Logged out.')
    return redirect('accounts:login')
