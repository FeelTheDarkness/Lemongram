from django.shortcuts import render, redirect
from .forms import SignUpForm
from django.contrib.auth.decorators import login_required
from .models import Post, Follow
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login') # Redirect to login page after successful registration
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def create_post(request):
    if request.method == 'POST':
        # Logic to handle form submission, including the image
        caption = request.POST.get('caption')
        image = request.FILES.get('image')
        post = Post.objects.create(author=request.user, caption=caption, image=image)
        return redirect('feed') # Redirect to the feed after posting
    return render(request, 'core/create_post.html')


@login_required
def feed(request):
    followed_users = Follow.objects.filter(follower=request.user).values_list('followed', flat=True)
    posts = Post.objects.filter(author__in=followed_users).order_by('-created_at')
    return render(request, 'core/feed.html', {'posts': posts})

def profile(request, username):
    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=user).order_by('-created_at')
    # Add logic for follow/unfollow button
    return render(request, 'core/profile.html', {'profile_user': user, 'posts': posts})