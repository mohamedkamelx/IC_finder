from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class IC (models.Model):
    name=models.CharField(max_length=100)
    description = models.CharField(max_length=1000)
    creator=models.ForeignKey(User , on_delete=models.CASCADE, related_name='icss')
    image = models.ImageField(upload_to='ics/', null=True, blank=True)

    @property
    def pins(self):
        return list(self.pinss.values_list('value', flat=True))


class Pin(models.Model):
    ic=models.ForeignKey(IC , on_delete=models.CASCADE, related_name='pinss')
    name=models.CharField(max_length=100)
    value=models.DecimalField(max_digits=10, decimal_places=2)
