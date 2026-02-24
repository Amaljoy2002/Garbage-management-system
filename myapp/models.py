from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('AGENCY', 'Agency'),
        ('USER', 'User'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='USER')
    plain_password = models.CharField(max_length=255, blank=True)  # Stored as plain text as requested
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    full_name = models.CharField(max_length=255, blank=True)
    
    def __str__(self):
        return f"{self.username} ({self.role})"


class Area(models.Model):
    """Service areas/zones for garbage collection"""
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name}, {self.city}"


class Agency(models.Model):
    """Garbage collection agency"""
    STATUS_CHOICES = (
        ('PENDING', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )
    
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='agency_profile')
    agency_name = models.CharField(max_length=200)
    registration_number = models.CharField(max_length=100, unique=True)
    contact_person = models.CharField(max_length=100)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20)
    office_address = models.TextField()
    
    # Approval status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    rejection_reason = models.TextField(blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_agencies')
    
    # Assigned areas
    assigned_areas = models.ManyToManyField(Area, blank=True, related_name='agencies')
    
    # Stats
    total_pickups = models.IntegerField(default=0)
    completed_pickups = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Agencies"
    
    def __str__(self):
        return f"{self.agency_name} ({self.status})"


class Worker(models.Model):
    """Workers/employees of an agency"""
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='workers')
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    id_proof = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    assigned_area = models.ForeignKey(Area, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.agency.agency_name}"


class PickupRequest(models.Model):
    """Garbage pickup requests from users"""
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('ASSIGNED', 'Assigned'),
        ('SCHEDULED', 'Scheduled'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )
    
    WASTE_TYPE_CHOICES = (
        ('HOUSEHOLD', 'Household Waste'),
        ('RECYCLABLE', 'Recyclable'),
        ('ORGANIC', 'Organic/Green Waste'),
        ('HAZARDOUS', 'Hazardous'),
        ('ELECTRONIC', 'E-Waste'),
        ('BULK', 'Bulk/Large Items'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='pickup_requests')
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='pickup_requests')
    agency = models.ForeignKey(Agency, on_delete=models.SET_NULL, null=True, blank=True, related_name='pickup_requests')
    worker = models.ForeignKey(Worker, on_delete=models.SET_NULL, null=True, blank=True, related_name='pickup_requests')
    
    waste_type = models.CharField(max_length=20, choices=WASTE_TYPE_CHOICES, default='HOUSEHOLD')
    description = models.TextField(blank=True)
    address = models.TextField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    scheduled_date = models.DateField(null=True, blank=True)
    scheduled_time = models.TimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    # Payment details
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    payment_status = models.CharField(
        max_length=20, 
        choices=[('PENDING', 'Pending'), ('PAID', 'Paid')], 
        default='PENDING'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Pickup #{self.id} - {self.status}"


class Complaint(models.Model):
    """User complaints/reports"""
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('RESOLVED', 'Resolved'),
        ('REJECTED', 'Rejected'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='complaints')
    subject = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    admin_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Complaint #{self.id} - {self.subject}"


class Notification(models.Model):
    """In-app notifications for users"""
    TYPE_CHOICES = (
        ('SCHEDULED', 'Pickup Scheduled'),
        ('PAYMENT', 'Payment Pending'),
        ('COMPLETED', 'Pickup Completed'),
        ('OTHER', 'Other'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='OTHER')
    is_read = models.BooleanField(default=False)
    related_pickup = models.ForeignKey(PickupRequest, on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Notification for {self.user.username}: {self.notification_type}"


class Feedback(models.Model):
    """Feedback for completed pickups"""
    pickup = models.OneToOneField(PickupRequest, on_delete=models.CASCADE, related_name='feedback')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    agency_response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Feedback for Pickup #{self.pickup.id} - {self.rating} Stars"
