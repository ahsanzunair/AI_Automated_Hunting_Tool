from django.db import models
from django.utils import timezone

# Create your models here.

# models.py

from django.db import models

class ScrapData(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    price = models.CharField(max_length=50)
    sales = models.CharField(max_length=50)
    rating = models.CharField(max_length=10)
    seller = models.CharField(max_length=100)
    seller_rank = models.CharField(max_length=100)

    def __str__(self):
        return self.title

