from django.shortcuts import render


def index(request):
    x = {'name':'ayman','age':25}
    return render(request,'pages/index.html',x)
