from django.shortcuts import render
from .models import Line

def line_list(request):
    lines = Line.objects.all()
    context = {
        'lines': lines,
    }
    return render(request, 'transit/line_list.html', context)

def line_detail(request, line_id):
    line = Line.objects.get(id=line_id)
    context = {
        'line': line,
    }
    return render(request, 'transit/line_detail.html', context)