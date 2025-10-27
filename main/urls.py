from django.urls import path 
from .views import main,mlogin,register,search_list,logouty,add_ic,ic_details
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('', main,name='landing'),
    path('register/', register,name='register'),
    path('login/', mlogin,name='login'),
    path('list/', search_list,name='list'),
    path('logout/', logouty,name='logout'),
    path('add-ic/', add_ic,name='add-ic'),
    path('ic_details/<int:pk>', ic_details,name='ic_detail'),

]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)