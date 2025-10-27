from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from .models import IC, Pin
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
import json
from django.http import JsonResponse
import base64
from django.core.files.base import ContentFile
from decimal import Decimal

# Create your views here.

from math import sqrt

def euclidean_distance(v1, v2):
    """Compute Euclidean distance between two equal-length vectors."""
    return sqrt(sum((a - b) ** 2 for a, b in zip(v1, v2)))

def get_k_nearest_ics(target_vector, k=10):
    """Return the k nearest IC objects by vector distance."""
    target_dim = len(target_vector)
    candidates = IC.objects.all()
    valid_ics = [ic for ic in candidates if len(ic.pins) == target_dim]
    scored = []
    for ic in valid_ics:
        dist = euclidean_distance(target_vector, ic.pins)
        scored.append((dist, ic))
    scored.sort(key=lambda x: x[0])
    nearest = [ic for _, ic in scored[:k]]

    return nearest

def main(request):
    return render(request,'landing.html')

def search_list(request):
    if request.method =='GET':
        search=request.GET.get("search","")
        search2=request.GET.get("vect","")

        if search:
            ics = IC.objects.filter(name__icontains=search)
        elif search2:
            vector = [Decimal(x) for x in search2.split(",")]
            ics=get_k_nearest_ics(vector)
        else:
            ics= IC.objects.all()
        return render(request,'ic_list.html',{'ICs':ics})
    elif request.method =='POST':
        pass
    else:
        redirect('landing')

def register(request):
    if request.user.is_authenticated:
        return redirect('landing')
    if request.method =='GET':
        return render(request,'register.html')
    elif request.method =='POST':
        data = json.loads(request.body)
        username = data.get('name')
        password = data.get('password')
        if not username or not password:
            return JsonResponse({'error': 'Username and password required'}, status=400) 
        if User.objects.filter(username=username):
            return JsonResponse({'error': 'Username already exists'}, status=400)
        
        user = User.objects.create_user(username=username, password=password)
        login(request, user)
        return JsonResponse({'message': 'created'}, status=200)
    return redirect('landing')

def mlogin(request):
    if request.user.is_authenticated:
        return redirect('landing')
    if request.method =='GET':

        return render(request,'login.html')
    elif request.method =='POST':
        data = json.loads(request.body)
        username = data.get('name')
        password = data.get('password')
        if not username or not password:
            return JsonResponse({'error': 'Username and password required'}, status=400) 
        user = authenticate( username=username, password=password)
        if user is not None:
            login(request, user)
            return JsonResponse({'message': 'created'}, status=200)
        return JsonResponse({'error': 'Username and password wrong'}, status=400) 
    
def logouty(request):
    logout(request)
    return redirect('login')

@login_required
def add_ic(request):
    if request.method =='GET':
        return render(request,'ic_add.html')
    elif request.method =='POST':
        try:
            data = json.loads(request.body)
            name = data.get('name')
            description = data.get('description')
            image_data = data.get('image')
            pins_data = data.get('pins', [])
            if not name or not description or not image_data:
                return JsonResponse({
                    'error': 'Missing required fields'
                }, status=400)
            
            ic = IC.objects.create(name=name,description=description,creator=request.user)

            if image_data and image_data.startswith('data:image'):
                format, imgstr = image_data.split(';base64,')
                ext = format.split('/')[-1] 
                image_file = ContentFile(
                    base64.b64decode(imgstr),
                    name=f'ic_{ic.id}.{ext}'
                )
                ic.image.save(f'ic_{ic.id}.{ext}', image_file, save=True)

            
            for pin_data in pins_data:
                Pin.objects.create(
                    ic=ic,
                    name=pin_data.get('name', ''),
                    value=float(pin_data.get('voltage', 0))
                )
            
            return JsonResponse({
                'success': True,
                'message': 'IC component created successfully',
                'ic_id': ic.id
            }, status=201)
            
        except Exception as e:
            return JsonResponse({
                'error': str(e)
            }, status=500)
    
    return JsonResponse({
        'error': 'Invalid request method'
    }, status=405)

def ic_details(request,pk):
    ic = get_object_or_404(IC, pk=pk)
    return render(request, 'ic_detail.html', {'ic': ic})