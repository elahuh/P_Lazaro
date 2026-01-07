from django.urls import path
from .views import (
    BookListView, 
    HomePageView, 
    BookCreateView, 
    BookUpdateView, 
    BookDeleteView, 
    BookDetailView  
)
from . import views

urlpatterns = [
    path('', HomePageView.as_view(), name="home"),
    path('books/', BookListView.as_view(), name="book_list"),
    path('book/new/', BookCreateView.as_view(), name="book_create"),
    path('book/add-via-url/', views.add_via_url, name='book_add_via_url'),
    path('book/<slug:slug>/edit/', BookUpdateView.as_view(), name="book_update"),
    path('book/<slug:slug>/delete/', BookDeleteView.as_view(), name="book_delete"),
    path('book/<slug:slug>/', BookDetailView.as_view(), name="book_detail"),
]