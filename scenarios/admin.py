from django.contrib import admin
from django.urls import reverse, path
from django.utils.html import format_html
from django.http import HttpResponseRedirect
from .models import Scenario, Step

class StepInline(admin.TabularInline):
    model = Step
    extra = 1
    readonly_fields = ('delete_step',)

    def delete_step(self, obj):
        if obj.pk:
            return format_html('<a class="button" href="{}">Delete</a>',
                               reverse('admin:scenarios_step_delete', args=[obj.pk]))
        return ''

    delete_step.short_description = 'Delete Step'
    delete_step.allow_tags = True

@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    inlines = [StepInline]

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('delete_step/<int:step_id>/', self.admin_site.admin_view(self.delete_step), name='scenarios_step_delete'),
        ]
        return custom_urls + urls

    def delete_step(self, request, step_id):
        step = Step.objects.get(pk=step_id)
        step.delete()
        self.message_user(request, "Step deleted successfully")
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))