from django.db import models
from django.urls import reverse
from django.utils.text import slugify



class Book(models.Model):
    title = models.CharField(max_length=100)
    author = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    published_date = models.DateField(blank=True, null=True)
    isbn = models.CharField(max_length=13, blank=True, null=True)
    image = models.ImageField(upload_to='book_images/', blank=True, null=True)
    file = models.FileField(upload_to='books/', blank=True, null=True)
    external_url = models.URLField(blank=True, null=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    
    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('book_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        # Generate a slug from the title if missing, ensure uniqueness
        if not self.slug and self.title:
            base = slugify(self.title)[:110]
            slug = base
            counter = 1
            while Book.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
