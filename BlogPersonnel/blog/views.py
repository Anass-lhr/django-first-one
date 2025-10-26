from itertools import count
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.views import View
from django.contrib.auth.models import AnonymousUser
from django.db.models import Count


from support.models import Ticket
from .models import Category, Post,Like,Notification
from .forms import PostForm, CommentForm, SignalForm
from django.contrib.auth.decorators import login_required

# def home(request):
#     posts = Post.objects.all().order_by('-created_at')
#     if isinstance(request.user, AnonymousUser):
        
#         notifications = []  
#     else:
#         notifications = Notification.objects.filter(user=request.user, is_read=False)
#     return render(request, 'blog/home.html', {'posts': posts,'notifications': notifications})

def home(request):
    category_id = request.GET.get('category')
    sort_by_likes = request.GET.get('sort') == 'likes'

    posts = Post.objects.all()

    if category_id:
        posts = posts.filter(category__id=category_id)

    if sort_by_likes:
        posts = posts.annotate(num_likes=Count('likes')).order_by('-num_likes')

    categories = Category.objects.all()
    if isinstance(request.user, AnonymousUser):
        
        notifications = []  
    else:
        notifications = Notification.objects.filter(user=request.user, is_read=False)
    return render(request, 'blog/home.html', {
        'posts': posts,
        'categories': categories,'notifications': notifications
    })

@login_required
def post_create(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if isinstance(request.user, AnonymousUser):
        
        notifications = []  
    else:
        notifications = Notification.objects.filter(user=request.user, is_read=False)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('home')
    return render(request, 'blog/post_form.html', {'form': form,'notifications': notifications})

def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if isinstance(request.user, AnonymousUser):
        
        notifications = []  
    else:
        notifications = Notification.objects.filter(user=request.user, is_read=False)
    comments = post.comments.all()
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            Notification.objects.create(
            user=post.author,
            post = post,
            message=f"{request.user.username} a commenter votre post : {post.title}"
        )

            return redirect('post_detail', pk=pk)
    else:
        form = CommentForm()
    return render(request, 'blog/post_detail.html', {'post': post, 'comments': comments, 'form': form,'notifications': notifications})

@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    
    like = Like.objects.filter(post=post, user=request.user).first()
    if like:
        like.delete()
    else:
        Like.objects.create(post=post, user=request.user)
        Notification.objects.create(
            user=post.author,
            post = post,
            message=f"{request.user.username} a aimé votre post : {post.title}"
        )
    return redirect('post_detail', pk=pk)

@login_required
def signaler_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if isinstance(request.user, AnonymousUser):
        
        notifications = []  
    else:
        notifications = Notification.objects.filter(user=request.user, is_read=False)
    if request.method == 'POST':
        form = SignalForm(request.POST)
        if form.is_valid():
            signal = form.save(commit=False)
            signal.user = request.user
            signal.post = post
            signal.save()

            # Créer un ticket automatiquement pour ce signalement
            Ticket.objects.create(signalement=signal)

            return redirect('home')
    else:
        form = SignalForm()

    return render(request, 'blog/signal_post.html', {'form': form, 'post': post, 'notifications': notifications})


class  Postmodifier(View):
    def get(self ,request,id):
        post = Post.objects.get(id=id)
        if isinstance(request.user, AnonymousUser):
        
            notifications = []  
        else:
            notifications = Notification.objects.filter(user=request.user, is_read=False)
        form = PostForm(instance=post)
        return render(request, 'blog/post_form.html', {'form': form,'notifications': notifications})
    def post(self, request, id):
        if isinstance(request.user, AnonymousUser):
        
            notifications = []  
        else:
            notifications = Notification.objects.filter(user=request.user, is_read=False)
        post = Post.objects.get(id=id)
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('home')
        return render(request, 'blog/post_form.html', {'form': form,'notifications': notifications})

  
class PostSupprimer(View):
    def get(self, request, id):
        post = Post.objects.get(id=id)
        post.delete()
        return redirect('home')
    

def profile_view(request, user_id=None):
    if isinstance(request.user, AnonymousUser):
        
        notifications = []  
    else:
        notifications = Notification.objects.filter(user=request.user, is_read=False)
    if user_id:
        user = get_object_or_404(get_user_model(), id=user_id)
    else:
        user = request.user

    posts = Post.objects.filter(author=user).order_by('-created_at')
    
    return render(request, 'blog/profile.html', {'user_profile': user, 'posts': posts,'notifications': notifications})


@login_required
def mark_notifications_as_read(request):
    if isinstance(request.user, AnonymousUser):
        
        notifications = []  
    else:
        notifications = Notification.objects.filter(user=request.user, is_read=False)

    for notification in notifications:
        notification.is_read = True
        notification.save()
        if notification.post:
            return redirect('post_detail', pk=notification.post.pk)    
    return redirect('profile_view')