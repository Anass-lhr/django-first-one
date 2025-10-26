from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Room, Message, PrivateRoom
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def index(request):
    return render(request, 'chat/index.html')

@login_required
def room(request, room_name):
    # Get or create the room
    room, created = Room.objects.get_or_create(name=room_name)
    
    # Get the last 50 messages for this room
    messages = Message.objects.filter(room=room).order_by('-timestamp')[:50][::-1]
    
    return render(request, 'chat/room.html', {
        'room_name': room_name,
        'room': room,
        'messages': messages,
    })

@login_required
def user_list(request):
    """Show list of users to chat with"""
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat/user_list.html', {'users': users})

@login_required
def private_chat(request, user_id):
    """Start or continue private chat with specific user"""
    other_user = User.objects.get(id=user_id)
    
    # Find existing private room or create new one
    private_room = None
    user_rooms = PrivateRoom.objects.filter(participants=request.user)
    
    for room in user_rooms:
        if room.participants.filter(id=other_user.id).exists():
            private_room = room
            break
    
    if not private_room:
        private_room = PrivateRoom.objects.create()
        private_room.participants.add(request.user, other_user)
    
    # Get the messages for this private room
    messages = Message.objects.filter(room=None, private_room=private_room).order_by('-timestamp')[:50][::-1]
    
    return render(request, 'chat/private_room.html', {
        'room_name': private_room.room_name,
        'other_user': other_user,
        'messages': messages,
        'private_room_id': private_room.id
    })