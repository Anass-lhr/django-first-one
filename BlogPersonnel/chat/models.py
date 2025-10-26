
from django.db import models
from django.conf import settings

class Room(models.Model):
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class PrivateRoom(models.Model):
    """Model for private chats between two users"""
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='private_rooms')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        users = self.participants.all()
        if users.count() >= 2:
            return f"Chat between {users[0]} and {users[1]}"
        return f"Private room {self.id}"
    
    @property
    def room_name(self):
        """Create a unique, deterministic room name for WebSocket groups"""
        users = sorted([str(user.id) for user in self.participants.all()])
        return f"private_{'_'.join(users)}"
class Message(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='messages', null=True, blank=True)
    private_room = models.ForeignKey(PrivateRoom, on_delete=models.CASCADE, related_name='messages', null=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='messages')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.user.username}: {self.content}"
    