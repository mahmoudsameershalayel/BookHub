from django.shortcuts import render, redirect
from accounts_app.models import User
import bcrypt

# Create your views here.
def register_page(request):
    error_keys = ['error_first_name', 'error_last_name', 'error_email', 'error_password', 'error_confirm_pw']
    form_keys = ['form_first_name', 'form_last_name', 'form_email']
    ctx = {k: request.session.pop(k, '') for k in error_keys + form_keys}
    return render(request, 'accounts_app/register.html', ctx)

def login_page(request):
    ctx = {
        'error_login': request.session.pop('error_login', None),
        'form_email': request.session.pop('form_email', ''),
    }
    return render(request, 'accounts_app/login.html', ctx)

def register(request):
    if request.method != 'POST':
        return redirect('register_page')

    errors = User.objects.basic_validator(request.POST)
    if errors:
        for key, val in errors.items():
            request.session[f'error_{key}'] = val
        request.session['form_first_name'] = request.POST.get('first_name', '')
        request.session['form_last_name'] = request.POST.get('last_name', '')
        request.session['form_email'] = request.POST.get('email', '')
        return redirect('register_page')

    hashed = bcrypt.hashpw(request.POST['password'].encode(), bcrypt.gensalt()).decode()
    user = User.objects.create(
        first_name=request.POST['first_name'],
        last_name=request.POST['last_name'],
        email=request.POST['email'],
        password=hashed,
        role='user',
    )
    request.session['userid'] = user.id
    request.session['user_name'] = user.first_name
    request.session['role'] = user.role
    return redirect('index')

def login(request):
    if request.method != 'POST':
        return redirect('login_page')

    email = request.POST.get('email', '').strip()
    password = request.POST.get('password', '').strip()

    user = User.objects.filter(email__iexact=email).first()
    if not user or not bcrypt.checkpw(password.encode(), user.password.encode()):
        request.session['error_login'] = "Invalid email or password."
        request.session['form_email'] = email
        return redirect('login_page')

    request.session['userid'] = user.id
    request.session['user_name'] = user.first_name
    request.session['role'] = user.role

    if user.role == 'admin':
        return redirect('admin_dashboard')
    return redirect('index')

def logout(request):
    request.session.flush()
    return redirect('login_page')
