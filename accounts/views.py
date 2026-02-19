from django.shortcuts import render, redirect
from django.contrib.auth import login as django_login, authenticate, logout as django_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserLoginForm
from transit.models import FavoriteLine, FavoriteStation
from complaints.models import Complaint
from django.urls import reverse


def register(request):
    if request.user.is_authenticated:
        messages.info(request, 'Već ste prijavljeni.')
        return redirect('transit:line_list')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()

            django_login(request, user)
            messages.success(request, f'Dobrodošli, {user.username}!')
            return redirect('transit:line_list')
        else:
            messages.error(request, 'Molimo ispravite greške u formi.')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login(request):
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
                django_login(request, user)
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


@login_required
def logout(request):
    username = request.user.username if request.user.is_authenticated else None
    django_logout(request)
    if username:
        messages.info(request, f'Doviđenja, {username}!')
    return redirect('accounts:login')


@login_required
def profile(request):
    favorite_lines = FavoriteLine.objects.filter(user=request.user).select_related('line')
    favorite_stations = FavoriteStation.objects.filter(user=request.user).select_related('station')

    user_complaints = []
    if request.user.role == 'PASSENGER':
        user_complaints = Complaint.objects.filter(
            passenger=request.user
        ).order_by('-created_at')[:5]

    context = {
        'favorite_lines': favorite_lines,
        'favorite_stations': favorite_stations,
        'user_complaints': user_complaints,
    }

    return render(request, 'accounts/profile.html', context)


@login_required
def remove_favorite_line(request, pk):
    if request.method == 'POST':
        favorite = FavoriteLine.objects.filter(user=request.user, line_id=pk).first()
        if favorite:
            line_name = favorite.line.name
            line_id = favorite.line.id
            favorite.delete()

            undo_url = reverse('accounts:undo_remove_favorite_line', kwargs={'pk': line_id})
            message = f'Linija {line_name} uklonjena iz favorita. <a href="{undo_url}" class="alert-link">Vrati nazad</a>'
            messages.success(request, message, extra_tags='safe')

    return redirect('accounts:profile')


@login_required
def undo_remove_favorite_line(request, pk):
    FavoriteLine.objects.get_or_create(user=request.user, line_id=pk)
    messages.info(request, 'Linija vraćena u favorite.')
    return redirect('accounts:profile')


@login_required
def remove_favorite_station(request, pk):
    if request.method == 'POST':
        favorite = FavoriteStation.objects.filter(user=request.user, station_id=pk).first()
        if favorite:
            station_name = favorite.station.name
            station_id = favorite.station.id
            favorite.delete()

            undo_url = reverse('accounts:undo_remove_favorite_station', kwargs={'pk': station_id})
            message = f'Stanica {station_name} uklonjena iz favorita. <a href="{undo_url}" class="alert-link">Vrati nazad</a>'
            messages.success(request, message, extra_tags='safe')

    return redirect('accounts:profile')


@login_required
def undo_remove_favorite_station(request, pk):
    FavoriteStation.objects.get_or_create(user=request.user, station_id=pk)
    messages.info(request, 'Stanica vraćena u favorite.')
    return redirect('accounts:profile')
