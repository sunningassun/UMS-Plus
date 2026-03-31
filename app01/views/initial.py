from django.shortcuts import render,redirect

def open(request):
    return render(request,'initial.html')