from django.contrib import messages
from django.shortcuts import redirect, render
from django.contrib.auth import login, logout
from .forms import FormUserregister,CustomAuthenticationForm


def register(request):
    if request.method == 'POST':
        form = FormUserregister(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Inscription réussie !")
            return redirect('home')
    else:
        form = FormUserregister()
    return render(request, 'accounts/register.html', {'form_register': form})


def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Connexion réussie !")
            return redirect('home')
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe invalide.")
    else:
        form = CustomAuthenticationForm()
    return render(request, 'accounts/login.html', {'form_login': form})



def logout_view(request):
    logout(request)
    return redirect('login')

