from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import TemplateView, ListView, DetailView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.http import JsonResponse
from django import forms
from django.utils import timezone
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db import transaction, models
from .models import Book

# Custom form with better validation and widgets
class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'description', 'published_date', 'isbn', 'image', 'file']
        widgets = {
            'published_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'placeholder': 'YYYY-MM-DD'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter title (e.g., paper or dataset name)'
            }),
            'author': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter author or lead researcher'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Brief description or abstract'
            }),
            'isbn': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter 13-digit ISBN'
            }),
        }
        help_texts = {
            'published_date': 'Format: YYYY-MM-DD',
            'isbn': 'Optional identifier (ISBN/DOI)',
            'image': 'Max file size: 5MB (optional cover or figure)',
            'file': 'Optional research file (PDF, dataset). Max 50MB.'
        }
        error_messages = {
            'title': {
                'required': 'Title is required.',
                'max_length': 'Title cannot exceed 100 characters.'
            },
            'author': {
                'required': 'Author or researcher is required.',
                'max_length': 'Author name cannot exceed 100 characters.'
            },
        }

    def clean_isbn(self):
        isbn = self.cleaned_data.get('isbn', '').strip()
        if isbn and len(isbn) != 13 and len(isbn) != 10:
            raise forms.ValidationError('ISBN must be 10 or 13 digits.')
        return isbn

    def clean_published_date(self):
        date = self.cleaned_data.get('published_date')
        if date and date > timezone.now().date():
            raise forms.ValidationError('Published date cannot be in the future.')
        return date

class HomePageView(TemplateView):
    model = Book
    template_name = 'myapp/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['recent_books'] = Book.objects.all().order_by('-id')[:5]
        return context

class BookListView(ListView):
    model = Book
    template_name = 'myapp/book_list.html'
    context_object_name = 'books'
    paginate_by = 9  # Show 9 books per page

    def get_queryset(self):
        queryset = super().get_queryset()
        # Optional: Add search/filter functionality here
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(
                models.Q(title__icontains=search_query) |
                models.Q(author__icontains=search_query) |
                models.Q(description__icontains=search_query)
            )
        return queryset.order_by('-id')

class BookDetailView(DetailView):
    model = Book
    template_name = 'myapp/book_detail.html'
    context_object_name = 'book'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['related_books'] = Book.objects.filter(
            author=self.object.author
        ).exclude(id=self.object.id)[:4]
        return context

class BookCreateView(CreateView):
    model = Book
    form_class = BookForm
    template_name = 'myapp/book_form.html'
    success_url = reverse_lazy('book_list')

    def form_valid(self, form):
        print("=== DEBUG: BookCreateView.form_valid() called ===")
        print(f"Form data: {form.cleaned_data}")
        
        try:
            with transaction.atomic():
                if not form.cleaned_data.get('published_date'):
                    form.instance.published_date = timezone.now().date()
                    print("✓ Set published_date to today")
                
                self.object = form.save()
                print(f"✓ Book saved! ID: {self.object.id}, Title: '{self.object.title}'")
                
                messages.success(self.request, f'Item "{self.object.title}" was created successfully!')
                
                if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': True,
                        'message': f'Item "{self.object.title}" created successfully!',
                        'book_id': self.object.id,
                        'book_title': self.object.title,
                        'book_author': self.object.author,
                        'redirect_url': str(self.success_url)
                    })
                
                return super().form_valid(form)
                
        except Exception as e:
            print(f"✗ Error saving item: {e}")
            messages.error(self.request, f'Error saving item: {str(e)}')

            if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': str(e)
                }, status=500)

            return self.form_invalid(form)

    def form_invalid(self, form):
        print("=== DEBUG: BookCreateView.form_invalid() called ===")
        print(f"Form errors: {form.errors}")

        if 'published_date' in form.errors:
            messages.warning(self.request, 'Please use date format: YYYY-MM-DD (e.g., 2023-05-15)')

        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data(),
                'error_message': 'Please fix the errors below.'
            }, status=400)

        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['example_date'] = timezone.now().date().strftime('%Y-%m-%d')
        context['action'] = 'Add'
        return context

class BookUpdateView(UpdateView):
    model = Book
    form_class = BookForm
    template_name = 'myapp/book_form.html'
    success_url = reverse_lazy('book_list')

    def form_valid(self, form):
        print("=== DEBUG: BookUpdateView.form_valid() called ===")
        print(f"Form data: {form.cleaned_data}")
        
        try:
            with transaction.atomic():
                self.object = form.save()
                print(f"✓ Item updated! ID: {self.object.id}, Title: '{self.object.title}'")
                
                messages.success(self.request, f'Item "{self.object.title}" was updated successfully!')
                

                if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': True,
                        'message': f'Book "{self.object.title}" updated successfully!',
                        'book_id': self.object.id,
                        'redirect_url': str(self.success_url)
                    })
                
                return super().form_valid(form)
                
        except Exception as e:
            print(f"✗ Error updating item: {e}")
            messages.error(self.request, f'Error updating item: {str(e)}')

            if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': str(e)
                }, status=500)

            return self.form_invalid(form)

    def form_invalid(self, form):
        print("=== DEBUG: BookUpdateView.form_invalid() called ===")
        print(f"Form errors: {form.errors}")
        
        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'errors': form.errors.get_json_data()
            }, status=400)
        
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['action'] = 'Edit'
        return context

class BookDeleteView(DeleteView):
    model = Book
    template_name = 'myapp/book_confirm_delete.html'
    success_url = reverse_lazy('book_list')

    def delete(self, request, *args, **kwargs):
        print("=== DEBUG: BookDeleteView.delete() called ===")
        self.object = self.get_object()
        book_title = self.object.title
        
        try:
            with transaction.atomic():
                self.object.delete()
                print(f"✓ Item deleted! Title: '{book_title}'")
                
                messages.success(request, f'Item "{book_title}" was deleted successfully!')
                
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': True,
                        'message': f'Book "{book_title}" deleted successfully!'
                    })
                
                return super().delete(request, *args, **kwargs)
                
        except Exception as e:
            print(f"✗ Error deleting item: {e}")
            messages.error(request, f'Error deleting item: {str(e)}')

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': str(e)
                }, status=500)

            return self.post(request, *args, **kwargs)

@csrf_exempt
def get_book_data(request, pk):
    """API endpoint to get book data for modal editing"""
    if request.method == 'GET':
        try:
            book = get_object_or_404(Book, pk=pk)
            data = {
                'success': True,
                'book': {
                    'id': book.id,
                    'title': book.title,
                    'author': book.author,
                    'description': book.description or '',
                    'published_date': book.published_date.strftime('%Y-%m-%d') if book.published_date else '',
                    'isbn': book.isbn or '',
                    'image_url': book.image.url if book.image else ''
                }
            }
            return JsonResponse(data)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
    return JsonResponse({'error': 'Invalid method'}, status=405)

from django.db import models