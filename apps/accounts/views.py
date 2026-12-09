import logging
import smtplib

from django.contrib import messages
from django.contrib.auth import login, views as auth_views
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView

from apps.core import throttle

from .forms import LoginForm, NewPasswordForm, PasswordResetRequestForm, RegisterForm
from .signals import masked_email

logger = logging.getLogger('maestro_sombra')

REMEMBER_ME_DAYS = 14
ACCOUNTS_PER_IP = 5
RESETS_PER_IP = 10
RESETS_PER_EMAIL = 3
LIMIT_MINUTES = 60
TOO_MANY = 'Se hicieron demasiadas solicitudes desde esta conexión. Espera una hora e inténtalo de nuevo.'


# ------------------------------------------------------------------------------
class GuestOnlyMixin:
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)


# ------------------------------------------------------------------------------
class LoginView(GuestOnlyMixin, auth_views.LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm

    def form_valid(self, form):
        response = super().form_valid(form)
        if form.cleaned_data.get('remember_me'):
            self.request.session.set_expiry(60 * 60 * 24 * REMEMBER_ME_DAYS)
        else:
            self.request.session.set_expiry(0)
        return response


# ------------------------------------------------------------------------------
class LogoutView(auth_views.LogoutView):
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        messages.info(request, 'Cerraste sesión correctamente.')
        return response


# ------------------------------------------------------------------------------
class RegisterView(GuestOnlyMixin, CreateView):
    template_name = 'accounts/register.html'
    form_class = RegisterForm

    def form_valid(self, form):
        ip = throttle.client_ip(self.request)
        if throttle.over_limit('register', ip, ACCOUNTS_PER_IP):
            logger.warning('Account creation limit reached: ip=%s', ip)
            form.add_error(None, TOO_MANY)
            return self.form_invalid(form)
        teacher = form.save()
        throttle.count('register', ip, LIMIT_MINUTES)
        logger.info('Teacher account created: %s', teacher.pk)
        login(self.request, teacher, backend='django.contrib.auth.backends.ModelBackend')
        self.request.session.set_expiry(0)
        messages.success(self.request, f'¡Bienvenido, {teacher.get_short_name()}! Tu cuenta fue creada.')
        return redirect('home')


# ------------------------------------------------------------------------------
class TermsView(TemplateView):
    template_name = 'accounts/terms.html'


# ------------------------------------------------------------------------------
class PasswordResetView(GuestOnlyMixin, auth_views.PasswordResetView):
    template_name = 'accounts/password_reset.html'
    form_class = PasswordResetRequestForm
    email_template_name = 'accounts/password_reset_email.txt'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_sent')

    def form_valid(self, form):
        ip, email = throttle.client_ip(self.request), form.cleaned_data['email'].strip().lower()
        if throttle.over_limit('reset-ip', ip, RESETS_PER_IP):
            logger.warning('Password reset limit reached: ip=%s', ip)
            form.add_error(None, TOO_MANY)
            return self.form_invalid(form)
        throttle.count('reset-ip', ip, LIMIT_MINUTES)
        if throttle.over_limit('reset-email', email, RESETS_PER_EMAIL):
            logger.warning('Password reset e-mail not sent again: %s', masked_email(email))
            return redirect(self.success_url)
        throttle.count('reset-email', email, LIMIT_MINUTES)
        try:
            return super().form_valid(form)
        except (smtplib.SMTPException, OSError):
            logger.exception('Password reset email could not be sent')
            form.add_error(None, 'No pudimos enviar el correo en este momento. Inténtalo de nuevo en unos minutos.')
            return self.form_invalid(form)


# ------------------------------------------------------------------------------
class PasswordResetSentView(auth_views.PasswordResetDoneView):
    template_name = 'accounts/password_reset_sent.html'


# ------------------------------------------------------------------------------
class PasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'
    form_class = NewPasswordForm
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        response = super().form_valid(form)
        logger.info('Password reset for: %s', form.user.pk)
        messages.success(self.request, 'Tu contraseña se cambió. Ya puedes iniciar sesión.')
        return response
