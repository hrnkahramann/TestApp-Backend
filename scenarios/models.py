from django.db import models

class Scenario(models.Model):
    name = models.CharField(max_length=255)  # Required field
    user = models.CharField(max_length=255, blank=True, null=True)  # Optional field
    version = models.CharField(max_length=10, blank=True, null=True)  # Optional field
    state = models.CharField(max_length=20, blank=True, null=True)  # Optional field
    description = models.TextField(blank=True, null=True)  # Optional field
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Step(models.Model):
    scenario = models.ForeignKey(Scenario, related_name='steps', on_delete=models.CASCADE)
    vtd_madde_no = models.CharField(max_length=255, unique=True) 
    topoloji = models.CharField(max_length=50,blank=True, null=True)  
    testAdimlari = models.TextField(max_length=255)  
    kabulKriteri = models.TextField()
    durum = models.CharField(max_length=255,blank=True, null=True)  
    yorum = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.testAdimlari

    def save(self, *args, **kwargs):
        if not self.vtd_madde_no:
            max_vtd = Step.objects.filter(scenario=self.scenario).count() + 1
            self.vtd_madde_no = f'VTD{max_vtd}'
        super(Step, self).save(*args, **kwargs)
