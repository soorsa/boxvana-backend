from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import User
from shop.models import Cart

@receiver(pre_save, sender=User)
def sync_admin_flags(sender, instance, **kwargs):
    if instance.role == "admin":
        instance.is_staff = True
        instance.is_superuser = True

@receiver(post_save, sender=User)
def create_cart(sender, instance, created, **kwargs):
    if created:
        Cart.objects.get_or_create(user=instance)
