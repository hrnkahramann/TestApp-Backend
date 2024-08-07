from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    can_edit_user = models.BooleanField(default=False)
    can_delete_user = models.BooleanField(default=False)
    can_edit_scenario = models.BooleanField(default=False)
    can_delete_scenario = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.can_edit_user = True
            self.can_delete_user = True
            self.can_edit_scenario = True
            self.can_delete_scenario = True
        elif self.is_staff:
            self.can_edit_user = False
            self.can_delete_user = False
            self.can_edit_scenario = True
            self.can_delete_scenario = True
        else:
            self.can_edit_user = False
            self.can_delete_user = False
            self.can_edit_scenario = False
            self.can_delete_scenario = False
        super(CustomUser, self).save(*args, **kwargs)

    def __str__(self):
        return self.username

class UserActivity(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    login_time = models.DateTimeField(null=True, blank=True)
    logout_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.login_time} - {self.logout_time}"
