from django.contrib import admin
from .models import Post,signaler,Category

admin.site.register(Post)
admin.site.register(signaler)
admin.site.register(Category)