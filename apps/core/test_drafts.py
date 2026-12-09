from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

TEMPLATES = Path(settings.BASE_DIR) / 'templates'
DRAFT_FORMS = {
    'students/student_page.html': 'data-draft="estudiante"',
    'adaptations/adapt_form.html': 'data-draft="adaptar-material"',
    'adaptations/lesson_setup.html': 'data-draft="adaptar-clase"',
    'adaptations/lesson_detail.html': 'data-draft="clase-',
    'adaptations/adaptation_edit.html': 'data-draft="ficha"',
    'evaluations/evaluation_form.html': 'data-draft="evaluacion"',
}


# ------------------------------------------------------------------------------
class DraftTests(SimpleTestCase):
    def test_every_long_form_keeps_its_work_in_progress(self):
        for template, marker in DRAFT_FORMS.items():
            self.assertIn(marker, (TEMPLATES / template).read_text(encoding='utf-8'), template)

    def test_the_script_never_keeps_files_or_passwords_and_drafts_expire(self):
        script = (Path(settings.BASE_DIR) / 'static' / 'js' / 'forms.js').read_text(encoding='utf-8')
        self.assertIn("const DRAFT_SKIPPED = ['file', 'password', 'hidden'", script)
        self.assertIn('window.localStorage', script)
        self.assertIn('const DRAFT_HOURS = 12;', script)
        self.assertIn('document.body.dataset.user', script)
        self.assertIn('navigator.onLine', script)
        self.assertIn('beforeunload', script)

    def test_the_page_knows_the_teacher_and_the_servers_answer(self):
        self.assertIn('data-user="{{ user.pk }}"', (TEMPLATES / 'base.html').read_text(encoding='utf-8'))
        self.assertEqual((TEMPLATES / 'includes' / 'messages.html').read_text(encoding='utf-8').count('data-server-message'), 2)

    def test_sign_in_and_password_forms_have_no_draft(self):
        for template in ('accounts/login.html', 'accounts/register.html', 'accounts/password_reset_confirm.html'):
            self.assertNotIn('data-draft', (TEMPLATES / template).read_text(encoding='utf-8'), template)
