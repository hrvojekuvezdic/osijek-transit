from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserLoginForm


def register_view(request):
    if request.user.is_authenticated:
        messages.info(request, 'Već ste prijavljeni.')
        return redirect('transit:line_list')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()

            login(request, user)
            messages.success(request, f'Dobrodošli, {user.username}!')
            return redirect('transit:line_list')
        else:
            messages.error(request, 'Molimo ispravite greške u formi.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        messages.info(request, 'Već ste prijavljeni.')
        return redirect('transit:line_list')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f'Dobrodošli nazad, {user.username}!')

                next_page = request.GET.get('next')
                if next_page:
                    return redirect(next_page)
                return redirect('home:home')
        else:
            messages.error(request, 'Pogrešno korisničko ime ili lozinka.')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    username = request.user.username if request.user.is_authenticated else None
    logout(request)
    if username:
        messages.info(request, f'Doviđenja, {username}!')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html', {'user': request.user})
