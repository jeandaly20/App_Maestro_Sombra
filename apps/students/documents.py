import functools
import io
import logging
import os
import re
import shutil
import subprocess  # nosec B404
import unicodedata
import uuid
from collections import namedtuple
from pathlib import Path

import pypdfium2 as pdfium
from django.conf import settings
from PIL import Image, ImageOps

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import transaction
from django.utils import timezone

from apps.core.fields import decrypt_bytes, encrypt_bytes

logger = logging.getLogger('maestro_sombra')

MAX_DOCUMENT_MB = 5
ACCEPT = 'application/pdf,image/jpeg,image/png'


# ------------------------------------------------------------------------------
SIGNATURES = {
    b'%PDF-': 'application/pdf',
    b'\x89PNG\r\n\x1a\n': 'image/png',
    b'\xff\xd8\xff': 'image/jpeg',
}
EXTENSIONS = {'application/pdf': 'pdf', 'image/png': 'png', 'image/jpeg': 'jpg'}


# ------------------------------------------------------------------------------
def detect_type(head):
    return next((kind for signature, kind in SIGNATURES.items() if head.startswith(signature)), None)


def _store(student, content, prefix):
    return default_storage.save(f'students/{student.teacher_id}/{student.pk}/{prefix}-{uuid.uuid4().hex}.bin',
                                ContentFile(encrypt_bytes(content)))


def save_document(student, uploaded, content_type, check=None):
    uploaded.seek(0)
    content = uploaded.read()
    old_path = student.diagnosis_file
    student.diagnosis_file = _store(student, content, 'respaldo')
    student.diagnosis_file_type = content_type
    student.diagnosis_check = check or check_document(student, content, content_type)
    logger.info('Diagnosis document stored for %s', student.pseudonym)
    return old_path


def save_consent(student, uploaded, content_type):
    uploaded.seek(0)
    old_path = student.consent_file
    student.consent_file = _store(student, uploaded.read(), 'autorizacion')
    student.consent_file_type = content_type
    student.diagnosis_consent_at = timezone.now()
    logger.info('Signed authorization stored for %s', student.pseudonym)
    return old_path


# ------------------------------------------------------------------------------
INSTITUTION_WORDS = {
    'UDAI_REPORT': ['udai', 'unidad distrital de apoyo', 'educacion especializada e inclusiva'],
    'MSP_CERTIFICATE': ['ministerio de salud', 'msp', 'calificacion de discapacidad', 'calificacion de la discapacidad',
                        'registro civil'],
    'DECE_REPORT': ['dece', 'consejeria estudiantil'],
    'CLINICAL_REPORT': ['psicolog', 'neurolog', 'psiquiatr', 'medico', 'medica'],
}
CONDITION_WORDS = {
    'DYSLEXIA': ['dislexia'],
    'DYSCALCULIA': ['discalculia'],
    'ADHD': ['tdah', 'deficit de atencion', 'hiperactividad'],
    'ASD': ['autismo', 'autista', 'tea', 'espectro autista'],
    'ID_MILD': ['discapacidad intelectual', 'intelectual'],
    'ID_MODERATE': ['discapacidad intelectual', 'intelectual'],
}
HEADER_CHARS = 400
MAX_PAGES_READ = 5
OCR_PAGES = 3
OCR_TIMEOUT_SECONDS = 40
OCR_MAX_SIDE = 2500
WINDOWS_TESSERACT = Path(r'C:\Program Files\Tesseract-OCR\tesseract.exe')
USER_TESSDATA = Path(os.getenv('LOCALAPPDATA', '')) / 'Tesseract-OCR' / 'tessdata'


# ------------------------------------------------------------------------------
@functools.lru_cache(maxsize=1)
def tesseract():
    command = settings.TESSERACT_CMD or shutil.which('tesseract') or (
        str(WINDOWS_TESSERACT) if WINDOWS_TESSERACT.exists() else '')
    if not command:
        return None
    data_dir = settings.TESSERACT_DATA_DIR or (
        str(USER_TESSDATA) if (USER_TESSDATA / 'spa.traineddata').exists() else '')
    base = [command] + (['--tessdata-dir', data_dir] if data_dir else [])
    try:
        listed = subprocess.run(base + ['--list-langs'], capture_output=True, text=True,  # nosec B603
                                timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    languages = set(listed.split())
    language = 'spa' if 'spa' in languages else 'eng' if 'eng' in languages else None
    return (base, language) if language else None


def prepared(image):
    image = ImageOps.exif_transpose(image).convert('L')
    image.thumbnail((OCR_MAX_SIDE, OCR_MAX_SIDE))
    return image


def run_ocr(image, *options):
    found = tesseract()
    if not found:
        return None
    buffer = io.BytesIO()
    image.save(buffer, 'PNG')
    base, language = found
    try:
        result = subprocess.run(base + ['stdin', 'stdout', '-l', language, *options], input=buffer.getvalue(),  # nosec B603
                                capture_output=True, timeout=OCR_TIMEOUT_SECONDS)
    except (OSError, subprocess.SubprocessError):
        logger.warning('OCR failed or timed out')
        return ''
    return result.stdout.decode('utf-8', errors='ignore')


def ocr_image(image):
    return run_ocr(prepared(image)) or ''


Word = namedtuple('Word', 'text line left top right bottom')


# ------------------------------------------------------------------------------
def ocr_words(image):
    output = run_ocr(image, '-c', 'tessedit_create_tsv=1')
    if output is None:
        return None
    words = []
    for row in output.splitlines()[1:]:
        cells = row.split('	')
        if len(cells) == 12 and cells[0] == '5' and cells[11].strip():
            left, top, width, height = map(int, cells[6:10])
            words.append(Word(cells[11].strip(), tuple(cells[2:5]), left, top, left + width, top + height))
    return words


def first_page_image(content, content_type):
    try:
        if content_type == 'application/pdf':
            pdf = pdfium.PdfDocument(io.BytesIO(content))
            try:
                image = pdf[0].render(scale=2.5).to_pil()
            finally:
                pdf.close()
        else:
            image = Image.open(io.BytesIO(content))
            image.load()
    except (pdfium.PdfiumError, OSError, IndexError):
        return None
    return prepared(image)


def scanned_pdf_text(content):
    try:
        pdf = pdfium.PdfDocument(io.BytesIO(content))
    except pdfium.PdfiumError:
        return ''
    try:
        return ' '.join(ocr_image(pdf[i].render(scale=2.5).to_pil()) for i in range(min(len(pdf), OCR_PAGES)))
    finally:
        pdf.close()


def document_text(content, content_type):
    if content_type == 'application/pdf':
        text = pdf_text(content)
        if len(text.strip()) >= 20:
            return text, 'text'
        return scanned_pdf_text(content), 'ocr'
    try:
        return ocr_image(Image.open(io.BytesIO(content))), 'ocr'
    except OSError:
        return '', 'ocr'


def plain(text):
    text = unicodedata.normalize('NFKD', text or '')
    return ''.join(c for c in text if not unicodedata.combining(c)).lower()


def has_word(text, word):
    if len(word) <= 5:
        return re.search(rf'\b{re.escape(word)}\b', text) is not None
    return word in text


def pdf_text(content):
    try:
        pdf = pdfium.PdfDocument(io.BytesIO(content))
    except pdfium.PdfiumError:
        return ''
    try:
        return ' '.join(pdf[i].get_textpage().get_text_bounded() for i in range(min(len(pdf), MAX_PAGES_READ)))
    finally:
        pdf.close()


def name_found(text, name):
    names = [word for word in plain(name).split() if len(word) > 2]
    found = [word for word in names if has_word(text, word)]
    return bool(names) and names[0] in found and (len(names) == 1 or len(found) >= 2)


def check_document(student, content, content_type):
    raw, method = document_text(content, content_type)
    text = ' '.join(plain(raw).split())
    if len(text) < 20:
        return {'readable': False, 'method': method}
    return {
        'readable': True,
        'method': method,
        'name': name_found(text, student.name),
        'institution': any(has_word(text[:HEADER_CHARS], word)
                           for word in INSTITUTION_WORDS.get(student.diagnosis_source, [])),
        'diagnosis': any(has_word(text, word) for condition in student.conditions
                         for word in CONDITION_WORDS.get(condition, [])),
    }


CHECK_LABELS = (('name', 'el nombre del estudiante'), ('institution', 'la institución del tipo de documento elegido'),
                ('diagnosis', 'su condición NEE'))


# ------------------------------------------------------------------------------
def listed(items):
    return ' y '.join([', '.join(items[:-1]), items[-1]]) if len(items) > 1 else items[0]


def document_error(check, name):
    if not check.get('readable'):
        if check.get('method') == 'ocr' and tesseract() is None:
            return 'Este servidor no puede leer fotos ni escaneos (OCR no instalado): sube el PDF digital del documento.'
        return ('No se pudo leer el documento (foto borrosa, oscura o escaneo de baja calidad). Sube una foto nítida, '
                'de frente y con buena luz, o el PDF original.')
    missing = [label for key, label in CHECK_LABELS if not check.get(key)]
    if not missing:
        return None
    return (f'El documento no coincide con el estudiante: no se encontró {listed(missing)}. Verifica que sea el '
            f'documento de {name}, que el tipo de documento elegido sea el correcto y que las NEE marcadas sean las '
            'del informe.')


def read_document(student):
    with default_storage.open(student.diagnosis_file, 'rb') as stored:
        return decrypt_bytes(stored.read())


def read_consent(student):
    with default_storage.open(student.consent_file, 'rb') as stored:
        return decrypt_bytes(stored.read())


DOCUMENT_FIELDS = ['diagnosis_file', 'diagnosis_file_type', 'diagnosis_consent_at', 'diagnosis_check',
                   'consent_file', 'consent_file_type']


# ------------------------------------------------------------------------------
def delete_files_on_commit(paths):
    paths = [path for path in paths if path]
    transaction.on_commit(lambda: [default_storage.delete(path) for path in paths])


def close_consents(student, *, paths=None, delete_files=False):
    from .models import ConsentStatus, StudentConsent

    consents = StudentConsent.objects.filter(student_id=student.pk, status=ConsentStatus.ACTIVE)
    if paths is not None:
        consents = consents.filter(signed_file__in=[path for path in paths if path])
    for consent in consents:
        if delete_files and consent.signed_file and consent.signed_file != student.consent_file:
            delete_files_on_commit([consent.signed_file])
        consent.status = ConsentStatus.REVOKED
        consent.revoked_at = timezone.now()
        consent.signed_file = ''
        consent.save(update_fields=['status', 'revoked_at', 'signed_file', 'updated_at'])


def save_ai_consent_file(student, uploaded):
    uploaded.seek(0)
    return _store(student, uploaded.read(), 'consentimiento')


def read_consent_record(consent):
    with default_storage.open(consent.signed_file, 'rb') as stored:
        return decrypt_bytes(stored.read())


def delete_document(student, *, save=True):
    if not (student.diagnosis_file or student.consent_file):
        return
    if student.pk:
        close_consents(student, paths=[student.consent_file])
    delete_files_on_commit([student.diagnosis_file, student.consent_file])
    student.diagnosis_file = student.diagnosis_file_type = ''
    student.consent_file = student.consent_file_type = ''
    student.diagnosis_consent_at = None
    student.diagnosis_check = None
    if save:
        student.save(update_fields=DOCUMENT_FIELDS + ['updated_at'])
    logger.info('Diagnosis document and authorization deleted for %s', student.pseudonym)


def download_name(student):
    return f'respaldo-{student.pseudonym}.{EXTENSIONS.get(student.diagnosis_file_type, "bin")}'


def consent_download_name(student):
    return f'autorizacion-{student.pseudonym}.{EXTENSIONS.get(student.consent_file_type, "bin")}'
