from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Departamento, Ticket, Usuario


class DepartamentoForm(forms.ModelForm):
    class Meta:
        model = Departamento
        fields = ['nombre_departamento', 'descripcion']
        widgets = {
            'nombre_departamento': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre del departamento...'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class CambiarEstadoForm(forms.ModelForm):
    class Meta:
        model = Departamento
        fields = ['habilitado']


class UsuarioForm(forms.ModelForm):
    rol = forms.ChoiceField(choices=[
        ('cliente', 'Cliente'),
        ('agente', 'Agente'),
        ('administrador', 'Administrador'),
    ])

    class Meta:
        model = Usuario
        fields = ('username', 'first_name', 'last_name', 'email', 'rol')


class UsuarioCreateForm(UserCreationForm):
    rol = UsuarioForm.base_fields['rol']

    class Meta(UsuarioForm.Meta):
        pass


class RegistroForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Usuario
        fields = ('username',)


class UsuarioEstadoForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ('habilitado',)


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ('titulo', 'descripcion', 'departamento', 'prioridad', 'estado', 'fecha_cierre')
        widgets = {
            'fecha_cierre': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'}
            ),
        }


class TicketAdminForm(TicketForm):
    class Meta(TicketForm.Meta):
        fields = (*TicketForm.Meta.fields, 'solicitante', 'asignado')


class TicketEstadoForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ('habilitado',)
