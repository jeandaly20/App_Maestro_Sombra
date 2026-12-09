import uuid

from django.contrib.postgres.fields import ArrayField
from django.db import models

from apps.adaptations.models import CurricularAdaptation
from apps.adaptations.pedagogical_relevance import SUPPORTS
from apps.core.choices import RecordStatus
from apps.core.fields import EncryptedTextField


# ------------------------------------------------------------------------------
class GoalAttainment(models.TextChoices):
    MUCH_LESS = 'MUCH_LESS', 'Mucho menos de lo esperado (−2)'
    LESS = 'LESS', 'Menos de lo esperado (−1)'
    EXPECTED = 'EXPECTED', 'Lo esperado (0)'
    MORE = 'MORE', 'Más de lo esperado (+1)'
    MUCH_MORE = 'MUCH_MORE', 'Mucho más de lo esperado (+2)'


GOAL_BELOW_EXPECTED = (GoalAttainment.MUCH_LESS, GoalAttainment.LESS)


# ------------------------------------------------------------------------------
class AutonomyLevel(models.TextChoices):
    AUTONOMOUS = 'AUTONOMOUS', 'Sin apoyo (autónomo)'
    OCCASIONAL_SUPPORT = 'OCCASIONAL_SUPPORT', 'Apoyo puntual'
    FREQUENT_SUPPORT = 'FREQUENT_SUPPORT', 'Apoyo frecuente'
    CONSTANT_SUPPORT = 'CONSTANT_SUPPORT', 'Apoyo constante'


# ------------------------------------------------------------------------------
class Comprehension(models.TextChoices):
    YES = 'YES', 'Sí, con facilidad'
    DIFFICULTY = 'DIFFICULTY', 'Dificultad en palabras o símbolos'
    NO = 'NO', 'No comprendió'


# ------------------------------------------------------------------------------
class Overload(models.TextChoices):
    NONE = 'NONE', 'No'
    MILD = 'MILD', 'Leve'
    EVIDENT = 'EVIDENT', 'Evidente'


# ------------------------------------------------------------------------------
class AchievementLevel(models.TextChoices):
    MASTERS = 'MASTERS', 'Domina los aprendizajes (9,00 a 10,00)'
    ACHIEVES = 'ACHIEVES', 'Alcanza los aprendizajes (7,00 a 8,99)'
    NEAR = 'NEAR', 'Está próximo a alcanzar (4,01 a 6,99)'
    NOT_YET = 'NOT_YET', 'No alcanza los aprendizajes (4,00 o menos)'


# ------------------------------------------------------------------------------
COMPREHENSION_SCORE = {'YES': 100, 'DIFFICULTY': 50, 'NO': 0}


# ------------------------------------------------------------------------------
SUPPORT_CHOICES = [(key, label[0].upper() + label[1:]) for key, (label, _words, _targets) in SUPPORTS.items()]
SUPPORT_KEYS = [key for key, _label in SUPPORT_CHOICES]


# ------------------------------------------------------------------------------
class EvaluationStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Borrador'
    FINAL = 'FINAL', 'Finalizada'


# ------------------------------------------------------------------------------
class Outcome(models.TextChoices):
    PENDING = 'PENDING', 'Pendiente de evaluación'
    NEEDS_SIMPLER = 'NEEDS_SIMPLER', 'Requiere mayor simplificación'
    VERIFIED = 'VERIFIED', 'Verificado en aula'
    SUCCESS = 'SUCCESS', 'Comprendido con éxito'


# ------------------------------------------------------------------------------
class Evaluation(models.Model):
    Status = EvaluationStatus

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    adaptation = models.OneToOneField(
        CurricularAdaptation, on_delete=models.CASCADE, related_name='evaluation',
        verbose_name='adaptación',
    )
    goal_attainment = models.CharField('logro del objetivo adaptado', max_length=10,
                                       choices=GoalAttainment.choices, blank=True)
    autonomy_level = models.CharField('nivel de apoyo', max_length=18,
                                      choices=AutonomyLevel.choices, blank=True)
    comprehension = models.CharField('comprensión', max_length=10, choices=Comprehension.choices, blank=True)
    overload = models.CharField('sobrecarga', max_length=8, choices=Overload.choices, blank=True)
    achievement_level = models.CharField('nivel de logro', max_length=8,
                                         choices=AchievementLevel.choices, blank=True)
    observation = EncryptedTextField('observación', blank=True, help_text='Se guarda cifrada.')
    regeneration_requested = models.BooleanField('solicita regeneración', default=False)
    supports_applied = ArrayField(models.CharField(max_length=24, choices=SUPPORT_CHOICES), default=list, blank=True,
                                  verbose_name='apoyos aplicados durante la actividad')
    supports_useful = ArrayField(models.CharField(max_length=24, choices=SUPPORT_CHOICES), default=list, blank=True,
                                 verbose_name='apoyos que el docente considera útiles')
    supports_note = EncryptedTextField('descripción de los apoyos aplicados', blank=True, help_text='Se guarda cifrada.')
    status = models.CharField('estado', max_length=5, choices=Status.choices, default=Status.DRAFT)
    ai_recommendation = models.TextField('recomendación de la IA', blank=True)
    recommended_at = models.DateTimeField('fecha de la recomendación', null=True, blank=True)
    recommendation_source = models.CharField('origen de la recomendación', max_length=5, blank=True,
                                             choices=[('AI', 'Generada por IA'), ('LOCAL', 'Generada con reglas locales')])
    recommendation_note = models.CharField('motivo del origen', max_length=200, blank=True)
    local_recommendations = models.JSONField('recomendaciones locales', default=list, blank=True)
    recommendation_reviewed_at = models.DateTimeField('recomendación revisada por el docente', null=True, blank=True)
    record_status = models.CharField('estado del registro', max_length=8, choices=RecordStatus.choices,
                                     default=RecordStatus.ACTIVE)
    created_at = models.DateTimeField('creado', auto_now_add=True)
    updated_at = models.DateTimeField('actualizado', auto_now=True)

    class Meta:
        db_table = 'trx_evaluation'
        ordering = ['-updated_at']
        verbose_name = 'evaluación'
        verbose_name_plural = 'evaluaciones'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=EvaluationStatus.values), name='evaluation_status_valid'
            ),
            models.CheckConstraint(
                condition=models.Q(autonomy_level='') | models.Q(autonomy_level__in=AutonomyLevel.values),
                name='evaluation_autonomy_valid',
            ),
            models.CheckConstraint(
                condition=models.Q(comprehension='') | models.Q(comprehension__in=Comprehension.values),
                name='evaluation_comprehension_valid',
            ),
            models.CheckConstraint(
                condition=models.Q(overload='') | models.Q(overload__in=Overload.values),
                name='evaluation_overload_valid',
            ),
            models.CheckConstraint(
                condition=models.Q(goal_attainment='') | models.Q(goal_attainment__in=GoalAttainment.values),
                name='evaluation_goal_valid',
            ),
            models.CheckConstraint(
                condition=models.Q(achievement_level='') | models.Q(achievement_level__in=AchievementLevel.values),
                name='evaluation_achievement_valid',
            ),
            models.CheckConstraint(
                condition=models.Q(status=EvaluationStatus.DRAFT)
                | (~models.Q(autonomy_level='') & ~models.Q(comprehension='')),
                name='evaluation_final_is_complete',
            ),
            models.CheckConstraint(
                condition=models.Q(ai_recommendation='') | models.Q(recommended_at__isnull=False),
                name='evaluation_recommendation_has_date',
            ),
            models.CheckConstraint(
                condition=models.Q(record_status__in=RecordStatus.values), name='evaluation_record_status_valid'
            ),
            models.CheckConstraint(
                condition=models.Q(supports_applied__contained_by=SUPPORT_KEYS), name='evaluation_supports_applied_valid'
            ),
            models.CheckConstraint(
                condition=models.Q(supports_useful__contained_by=models.F('supports_applied')),
                name='evaluation_supports_useful_were_applied',
            ),
        ]

    @property
    def outcome(self):
        if self.status != EvaluationStatus.FINAL:
            return Outcome.PENDING
        if (self.goal_attainment in GOAL_BELOW_EXPECTED or self.comprehension == Comprehension.NO
                or self.overload == Overload.EVIDENT or self.achievement_level == AchievementLevel.NOT_YET
                or self.autonomy_level == AutonomyLevel.CONSTANT_SUPPORT):
            return Outcome.NEEDS_SIMPLER
        if (self.comprehension == Comprehension.YES and self.autonomy_level == AutonomyLevel.AUTONOMOUS
                and self.goal_attainment not in GOAL_BELOW_EXPECTED):
            return Outcome.SUCCESS
        return Outcome.VERIFIED

    def answers(self):
        rows = [
            ('Logro del objetivo adaptado', self.get_goal_attainment_display()),
            ('Nivel de apoyo', self.get_autonomy_level_display()),
            ('Comprensión de las instrucciones y del material', self.get_comprehension_display()),
            ('Sobrecarga cognitiva o fatiga', self.get_overload_display()),
            ('Nivel de logro (escala del Ministerio de Educación)', self.get_achievement_level_display()),
        ]
        return [(question, answer) for question, answer in rows if answer]

    @property
    def supports_applied_labels(self):
        return [dict(SUPPORT_CHOICES)[key] for key in self.supports_applied if key in dict(SUPPORT_CHOICES)]

    @property
    def supports_useful_labels(self):
        return [dict(SUPPORT_CHOICES)[key] for key in self.supports_useful if key in dict(SUPPORT_CHOICES)]

    def __str__(self):
        return f'Evaluación de {self.adaptation.code}'


# ------------------------------------------------------------------------------
class RecommendationDecision(models.TextChoices):
    CONSIDERED = 'CONSIDERED', 'La tendré en cuenta'
    DISMISSED = 'DISMISSED', 'No aplica por ahora'


# ------------------------------------------------------------------------------
class RecommendationReview(models.Model):
    Decision = RecommendationDecision

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='recommendation_reviews',
                                verbose_name='estudiante')
    key = models.CharField('recomendación', max_length=120)
    evidence = models.CharField('huella de la evidencia', max_length=64)
    decision = models.CharField('decisión', max_length=10, choices=Decision.choices)
    decided_at = models.DateTimeField('fecha de la revisión', auto_now=True)

    class Meta:
        db_table = 'trx_recommendation_review'
        verbose_name = 'revisión de recomendación'
        verbose_name_plural = 'revisiones de recomendaciones'
        constraints = [
            models.UniqueConstraint(fields=['student', 'key'], name='recommendation_review_unique'),
            models.CheckConstraint(condition=models.Q(decision__in=RecommendationDecision.values),
                                   name='recommendation_review_decision_valid'),
        ]

    def __str__(self):
        return f'{self.key} · {self.get_decision_display()}'
