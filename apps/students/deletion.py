import logging
from dataclasses import dataclass

from django.core.files.storage import default_storage
from django.db import transaction

from apps.adaptations.models import CurricularAdaptation, LessonAdaptation
from apps.evaluations.models import Evaluation

logger = logging.getLogger('maestro_sombra')


# ------------------------------------------------------------------------------
@dataclass
class DeletionSummary:
    worksheets: int
    classes: int
    evaluations: int
    consents: int
    has_document: bool


# ------------------------------------------------------------------------------
def summary(student):
    return DeletionSummary(
        worksheets=CurricularAdaptation.objects.filter(student=student).count(),
        classes=LessonAdaptation.objects.filter(student=student).count(),
        evaluations=Evaluation.objects.filter(adaptation__student=student).count(),
        consents=student.consents.count(),
        has_document=bool(student.diagnosis_file or student.consent_file),
    )


def stored_files(student):
    paths = [student.diagnosis_file, student.consent_file]
    paths += list(student.consents.values_list('signed_file', flat=True))
    paths += [adaptation.pdf.name for adaptation in CurricularAdaptation.objects.filter(student=student)
              if adaptation.pdf]
    return sorted({path for path in paths if path})


def delete_permanently(student):
    pseudonym, paths = student.pseudonym, stored_files(student)
    with transaction.atomic():
        student.delete()
        transaction.on_commit(lambda: [default_storage.delete(path) for path in paths
                                       if default_storage.exists(path)])
    logger.info('Student permanently deleted: %s (%s files)', pseudonym, len(paths))
