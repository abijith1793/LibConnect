from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .forms import CustomUserCreationForm, ProfileForm, BookForm
from .models import Profile, Book
from django.db.models import Q
from django.contrib import messages


def home(request):
    return render(request, 'library/home.html')

def signup(request):
    if request.method == 'POST':
        user_form = CustomUserCreationForm(request.POST)
        profile_form = ProfileForm(request.POST)

        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save()

            # get the auto-created profile from the signal
            profile = user.profile  
            profile.full_name = profile_form.cleaned_data['full_name']
            profile.bio = profile_form.cleaned_data['bio']
            profile.favourite_author = profile_form.cleaned_data['favourite_author']
            profile.favourite_category = profile_form.cleaned_data['favourite_category']
            profile.save()

            login(request, user)
            messages.success(request, f'🎉 Welcome, {user.username}! Your account has been created.')
            return redirect('library:profile')
    else:
        user_form = CustomUserCreationForm()
        profile_form = ProfileForm()

    return render(request, 'registration/signup.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })



def profile(request):
    profile = request.user.profile
    return render(request, 'library/profile.html', {'profile': profile})

def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.uploaded_by = request.user
            book.save()
            messages.success(request, '📘 Book added successfully!')
            return redirect('library:book_list')
    else:
        form = BookForm()
    return render(request, 'library/book_form.html', {'form': form})


def book_list(request):
    query = request.GET.get('q')
    if query:
        books = Book.objects.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(genre__icontains=query)
        )
    else:
        books = Book.objects.all()
    return render(request, 'library/book_list.html', {'books': books, 'query': query})


@login_required
def edit_book(request, pk):
    book = Book.objects.get(pk=pk)
    if book.uploaded_by != request.user:
        return HttpResponseForbidden("You are not allowed to edit this book.")

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Book updated successfully!')
            return redirect('library:book_list')
    else:
        form = BookForm(instance=book)

    return render(request, 'library/book_form.html', {'form': form, 'edit': True})

@login_required
def delete_book(request, pk):
    book = Book.objects.get(pk=pk)
    if book.uploaded_by != request.user:
        return HttpResponseForbidden("You are not allowed to delete this book.")

    if request.method == 'POST':
        book.delete()
        messages.success(request, '🗑️ Book deleted successfully!')
        return redirect('library:book_list')


    return render(request, 'library/confirm_delete.html', {'book': book})

@login_required
def recommendations(request):
    profile = request.user.profile
    fav_author = profile.favourite_author
    fav_category = profile.favourite_category

    recommendations = Book.objects.none()

    # Only filter if user has preferences
    if fav_author or fav_category:
        query = Q()
        if fav_author:
            query |= Q(author__icontains=fav_author)
        if fav_category:
            query |= Q(genre__icontains=fav_category)

        recommendations = Book.objects.filter(query).exclude(
            uploaded_by=request.user
        ).distinct()

    # Fallback: Show latest 5 books if no recommendations found
    if not recommendations.exists():
        recommendations = Book.objects.exclude(uploaded_by=request.user).order_by('-uploaded_at')[:5]

    return render(request, 'library/recommendations.html', {
        'recommendations': recommendations
    })

@login_required
def custom_logout(request):
    logout(request)
    messages.info(request, "👋 You’ve been logged out successfully.")
    return redirect('library:home')


