from django.db import models
from django.utils import timezone
from django.db.models.signals import post_delete
from django.dispatch import receiver

# Choices for dropdowns to make data consistent
CATEGORY_CHOICES = (
    ('Men', 'Men'),
    ('Women', 'Women'),
    ('Kids', 'Kids'),
    ('Unisex', 'Unisex'),
)

SIZE_CHOICES = (
    ('XS', 'Extra Small'),
    ('S', 'Small'),
    ('M', 'Medium'),
    ('L', 'Large'),
    ('XL', 'Extra Large'),
    ('XXL', 'Double XL'),
)

CONDITION_CHOICES = (
    ('New', 'New with Tags'),
    ('Like New', 'Like New'),
    ('Good', 'Good'),
    ('Fair', 'Fair'),
)

class Item(models.Model):
    item_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    brand = models.CharField(max_length=50, default="Unknown")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default="Unisex")
    size = models.CharField(max_length=10, choices=SIZE_CHOICES, default='M')
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='Good')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to="home/images", default="")
    description = models.TextField(max_length=500, default="")
    slug = models.CharField(max_length=1000, default="")
    sellername = models.CharField(max_length=100, default="")
    pickuplocation = models.CharField(max_length=1000, default="")

    def __str__(self):
        return f"{self.name} - {self.size}"

class Order(models.Model):
    order_id = models.AutoField(primary_key=True)
    items_json = models.CharField(max_length=50000)
    name = models.CharField(max_length=900)
    email = models.CharField(max_length=1101)
    address = models.CharField(max_length=1101)
    city = models.CharField(max_length=1101)
    state = models.CharField(max_length=1101)
    zip_code = models.CharField(max_length=1011)
    phone = models.CharField(max_length=1011, default="")

    def __str__(self):
        return "ORDER ID: "+str(self.order_id) +", from - "+ str(self.state)+ ", city: " +str(self.city)

class TrackUpdate(models.Model):
    order = models.ForeignKey('Order', on_delete=models.CASCADE, default=12)
    update = models.CharField(max_length=9000, default="")
    daysleft = models.CharField(max_length=9000, default="")
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Order #{self.order.order_id} — {self.update[:40]}"

class OrderUpdate(models.Model):
    update_id = models.AutoField(primary_key=True)
    order_id = models.IntegerField(default="")
    update_desc = models.CharField(max_length=5000)
    # This is the field the admin panel is looking for!
    days_left = models.CharField(max_length=100, default="0")  
    timestamp = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.update_desc[0:7] + "..."

@receiver(post_delete, sender=Order)
def delete_trackupdates(sender, instance, **kwargs):
    TrackUpdate.objects.filter(order=instance).delete()