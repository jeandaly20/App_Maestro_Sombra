from django.db.models.signals import post_delete
from django.dispatch import receiver

from apps.materials.models import OriginalMaterial

from .figures import delete_figures
from .models import LessonPlan


# ------------------------------------------------------------------------------
@receiver(post_delete, sender=OriginalMaterial)
def delete_material_files(sender, instance, **kwargs):
    if instance.file:
        instance.file.delete(save=False)
    delete_figures(instance)


@receiver(post_delete, sender=LessonPlan)
def delete_lesson_files(sender, instance, **kwargs):
    for field in (instance.plan_file, instance.guide_file):
        if field:
            field.delete(save=False)
