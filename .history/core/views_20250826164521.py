from django.shortcuts import render, redirect
from .forms import SignUpForm
from django.contrib.auth.decorators import login_required
from .models import Post
from .models import Post, Follow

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


