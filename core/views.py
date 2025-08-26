from django.shortcuts import render, redirect
from .forms import SignUpForm, PostForm, CommentForm, UserForm, ProfileForm
from django.contrib.auth.decorators import login_required
from .models import Post, Follow, Profile, Like, Comment
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
import json
from django.db import transaction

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
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('feed')
    else:
        form = PostForm()
    return render(request, 'core/create_post.html', {'form': form})


@login_required
def feed(request):
    followed_users = Follow.objects.filter(follower=request.user).values_list('followed', flat=True)
    posts = Post.objects.filter(author__in=followed_users).order_by('-created_at')
    return render(request, 'core/feed.html', {'posts': posts})

def profile(request, username):
    user = get_object_or_404(User, username=username)
    profile, created = Profile.objects.get_or_create(user=user)
    posts = Post.objects.filter(author=user).order_by('-created_at')
    follower_count = user.followers.count()
    following_count = user.following.count()

    is_following = False
    if request.user.is_authenticated and request.user != user:
        is_following = Follow.objects.filter(follower=request.user, followed=user).exists()

    context = {
        'profile_user': user,
        'profile': profile,
        'posts': posts,
        'follower_count': follower_count,
        'following_count': following_count,
        'is_following': is_following
    }
    return render(request, 'core/profile.html', context)


@login_required
@transaction.atomic
def edit_profile(request):
    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect('profile', username=request.user.username)
    else:
        user_form = UserForm(instance=request.user)
        profile_form = ProfileForm(instance=request.user.profile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    return render(request, 'core/edit_profile.html', context)


@login_required
def post_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = Comment.objects.filter(post=post).order_by('created_at')

    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.post = post
            new_comment.author = request.user
            new_comment.save()
            return redirect('post_detail', post_id=post.id)
    else:
        comment_form = CommentForm()

    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
    }
    return render(request, 'core/post_detail.html', context)


@login_required
def like_post(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            post_id = data.get('post_id')
            if not post_id:
                return JsonResponse({'status': 'error', 'message': 'Post ID not provided'}, status=400)

            post = get_object_or_404(Post, id=post_id)

            like_instance, created = Like.objects.get_or_create(
                user=request.user,
                post=post
            )

            if created:
                liked = True
            else:
                like_instance.delete()
                liked = False

            new_like_count = post.likes.count()

            return JsonResponse({
                'status': 'ok',
                'liked': liked,
                'like_count': new_like_count
            })

        except Post.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Post not found'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)


@login_required
def follow_user(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')
            if not username:
                return JsonResponse({'status': 'error', 'message': 'Username not provided'}, status=400)

            user_to_follow = get_object_or_404(User, username=username)

            if user_to_follow == request.user:
                return JsonResponse({'status': 'error', 'message': 'You cannot follow yourself'}, status=400)

            follow_instance, created = Follow.objects.get_or_create(
                follower=request.user,
                followed=user_to_follow
            )

            if created:
                following = True
            else:
                follow_instance.delete()
                following = False

            new_follower_count = user_to_follow.followers.count()

            return JsonResponse({
                'status': 'ok',
                'following': following,
                'follower_count': new_follower_count
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)