from django.db import models

# Create your models here.

class Driver(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Shipment(models.Model):
    STATUS_CHOICES = [
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
        ('RTO', 'RTO'),
        ('PENDING', 'Pending'),
    ]

    PAYMENT_CHOICES = [
        ('CASH', 'Cash'),
        ('ONLINE', 'Online'),
    ]

    tracking_id = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_type = models.CharField(max_length=20, choices=PAYMENT_CHOICES)
    driver = models.ForeignKey(Driver, on_delete=models.CASCADE)
    created_at = models.DateField()
    attempt_count = models.IntegerField(default=1)

    def __str__(self):
        return self.tracking_id