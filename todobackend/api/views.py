from rest_framework import generics, permissions
from .serializers import TodoSerializer,TodoToggleCompleteSerializer
from todo.models import Todo
from django.db import IntergrityError
from django.contrib.auth.models import Users
from rest_framework.parsers import JSONParser
from rest_framework.authtoken.models import Token
from django.http import JsonResponse
from django.views.decorators.crsf import crsf_exempt
from dango.contrib.auth import authenticate

# Create your views here.
class TodoListCreate(generics.ListCreateAPIView):
    #LIstAPIView requires two mandatory attributes, serializer_clss and 
    #queryset.
    #We specify TodoSerializer whoch we have earlier implemented
    serializer_class = TodoSerializer
    permission_classes = [permissions.IsAuthenticated]

class TodoRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TodoSerializer
    permission_classes = [permissions.IsAuthenticated]


class TodoToggleComplete(generics.UpdateAPIView):
    serialier_class = TodoToggleCompleteSerializer
    permission_classes = [permissions.IsAuthenticated]

@crsf_exempt
def signup(request):
    if request.method == 'POST':
        try:
            data = JSONParser().parser(request) # Data is disctionary
            user = User.objects.create_user(
                username = data['username'],
                password = data['password'])
            user.save()

            token = Token.objects.create(user=user)
            return JsonResponse({'token':str(token)}, status=201)
        except IntegrityError:
            return JsonResponse(
                {'error':'username taken. chose another username'},
                status = 400)


@csrf_exempt
def login(request):
    if request.method == 'POST':
        data = JSONParser().parse(request)
        user = authenticate(
            request,
            username = data['username'],
            password = data['password'])
        if user is None:
            return JsonResponse(
                {'error': 'Unaable to login. check username and pasword'},
                status = 400)
        else: # Return user token
            try:
                token = Token.objects.get(user=user)
            except: # If token not in db, create a new one
                token = Token.objects.create(user=user)
                return JsonResponse({'token':str(token)},status=201)

    def get_queryset(self):
        user = self.request.user
        return Todo.objects.filter(user=user).order_by('-created') 
    

    def perform_create(self, serializer):
        #serializer holds a django model
        serializer.save(user=self.request.user)