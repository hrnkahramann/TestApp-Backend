from django.db import models

class Scenario(models.Model):
    step = models.CharField(max_length=100)
    success_criteria = models.TextField()

    def __str__(self):
        return self.step
