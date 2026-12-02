

from django.db import models # type: ignore
import os

class Register(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128) 
    created_at = models.DateTimeField(auto_now_add=True)
    login_count = models.IntegerField(default=0) 
    profile_pic = models.ImageField(upload_to="profile_pics/", blank=True, null=True)   # <-- ye nayi line

    def __str__(self):
        return self.email


class LoginLog(models.Model):
    name = models.CharField(max_length=100)
    email = models.CharField(max_length=254)
    password = models.CharField(max_length=256) 
    logged_in_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.email} - {self.logged_in_at}"




class UserMedia(models.Model):
    user = models.ForeignKey(Register, on_delete=models.CASCADE, related_name="media")
    file = models.FileField(upload_to="user_media/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_video(self):
        return os.path.splitext(self.file.name)[1].lower() in (".mp4", ".webm", ".mov")

class ProfileChangeRequest(models.Model):
    STATUS = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("done", "Done"),
        ("rejected", "Rejected"),
    ]
    user = models.ForeignKey(Register, on_delete=models.CASCADE, related_name="profile_requests")
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name} - {self.status}"