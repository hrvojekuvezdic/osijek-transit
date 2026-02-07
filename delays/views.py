from django.shortcuts import render

from .models import Delay

def delay_list(request):
    delays = Delay.objects.all()
    context = {
        'delays': delays,
    }
    return render(request, 'delays/delay_list.html', context)

def delay_create(request):
    pass