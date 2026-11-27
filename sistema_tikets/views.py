from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from rest_framework import permissions, viewsets
from rest_framework.authentication import SessionAuthentication

from . import models
from . import serializer
from .forms import (
    CambiarEstadoForm, DepartamentoForm, RegistroForm, TicketAdminForm, TicketEstadoForm,
    TicketForm, UsuarioCreateForm, UsuarioEstadoForm, UsuarioForm,
)


def cuenta_habilitada(usuario):
    return usuario.is_authenticated and usuario.is_active and usuario.habilitado


def es_administrador(usuario):
    return cuenta_habilitada(usuario) and (
        usuario.is_superuser or usuario.rol == 'administrador'
    )


def tickets_visibles(usuario):
    tickets = models.Ticket.objects.select_related(
        'solicitante', 'asignado', 'departamento', 'prioridad', 'estado'
    ).order_by('-pk')
    if es_administrador(usuario):
        return tickets
    return tickets.filter(solicitante_id=usuario.pk)


def bienvenida(request):
    return render(request, "bienvenida.html")


def registro(request):
    if request.user.is_authenticated:
        return redirect('bienvenida')

    form = RegistroForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        usuario = form.save()
        login(request, usuario)
        messages.success(request, 'Cuenta creada. ¡Bienvenido!')
        return redirect('bienvenida')

    return render(request, 'registros_y_seciones/registro.html', {'form': form})


class GestionView(LoginRequiredMixin):
    login_url = reverse_lazy('login')
    admin_only = False

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and (
            not cuenta_habilitada(request.user)
            or (self.admin_only and not es_administrador(request.user))
        ):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


class DepartamentoListView(GestionView, ListView):
    model = models.Departamento
    template_name = 'sistema_tikets/departamentos/lista_departamentos.html'


class DepartamentoCreateView(GestionView, CreateView):
    admin_only = True
    model = models.Departamento
    form_class = DepartamentoForm
    template_name = 'sistema_tikets/departamentos/crear_departamento.html'
    success_url = reverse_lazy('listado_departamentos')


class DepartamentoUpdateView(GestionView, UpdateView):
    admin_only = True
    model = models.Departamento
    form_class = DepartamentoForm
    template_name = 'sistema_tikets/departamentos/editar_departamento.html'
    success_url = reverse_lazy('listado_departamentos')


class CambiarEstadoView(GestionView, UpdateView):
    admin_only = True
    model = models.Departamento
    form_class = CambiarEstadoForm
    http_method_names = ['post', 'options']
    success_url = reverse_lazy('listado_departamentos')


class DepartamentoDetailView(GestionView, DetailView):
    model = models.Departamento
    template_name = 'sistema_tikets/departamentos/detalle_departamento.html'
    context_object_name = 'departamento'


class GestionAPIPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return es_administrador(request.user) or (
            cuenta_habilitada(request.user)
            and request.method in view.metodos_usuario
        )


class GestionViewSet(viewsets.ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [GestionAPIPermission]
    metodos_usuario = ()


class CatalogoViewSet(GestionViewSet):
    metodos_usuario = permissions.SAFE_METHODS


class UsuarioViewSet(GestionViewSet):
    queryset = models.Usuario.objects.all()
    serializer_class = serializer.UsuarioSerializer
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']


class DepartamentoViewSet(CatalogoViewSet):
    queryset = models.Departamento.objects.all()
    serializer_class = serializer.DepartamentoSerializer
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']


class PrioridadViewSet(CatalogoViewSet):
    queryset = models.Prioridad.objects.all()
    serializer_class = serializer.PrioridadSerializer


class EstadoViewSet(CatalogoViewSet):
    queryset = models.Estado.objects.all()
    serializer_class = serializer.EstadoSerializer


class TicketViewSet(GestionViewSet):
    metodos_usuario = (*permissions.SAFE_METHODS, 'POST')
    queryset = models.Ticket.objects.all()
    serializer_class = serializer.TicketSerializer
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']

    def get_queryset(self):
        return tickets_visibles(self.request.user)

    def get_serializer(self, *args, **kwargs):
        ticket_serializer = super().get_serializer(*args, **kwargs)
        if not es_administrador(self.request.user):
            for campo in ('solicitante', 'asignado', 'habilitado'):
                ticket_serializer.fields[campo].read_only = True
        return ticket_serializer

    def perform_create(self, ticket_serializer):
        usuario = self.request.user
        if es_administrador(usuario):
            ticket_serializer.save()
        else:
            ticket_serializer.save(solicitante=usuario, asignado=usuario)


class TicketComentarioViewSet(GestionViewSet):
    queryset = models.TicketComentario.objects.all()
    serializer_class = serializer.TicketComentarioSerializer


class TicketAdjuntoViewSet(GestionViewSet):
    queryset = models.TicketAdjunto.objects.all()
    serializer_class = serializer.TicketAdjuntoSerializer


class UsuarioGestionView(GestionView):
    admin_only = True
    model = models.Usuario
    success_url = reverse_lazy('listado_usuarios')


class UsuarioListView(UsuarioGestionView, ListView):
    template_name = 'sistema_tikets/gestion/usuarios.html'


class UsuarioCreateView(UsuarioGestionView, CreateView):
    form_class = UsuarioCreateForm
    template_name = 'sistema_tikets/gestion/formulario.html'
    extra_context = {'titulo': 'Crear usuario', 'ruta_listado': 'listado_usuarios'}


class UsuarioUpdateView(UsuarioGestionView, UpdateView):
    form_class = UsuarioForm
    template_name = 'sistema_tikets/gestion/formulario.html'
    extra_context = {'titulo': 'Editar usuario', 'ruta_listado': 'listado_usuarios'}


class UsuarioDetailView(UsuarioGestionView, DetailView):
    template_name = 'sistema_tikets/gestion/usuario_detalle.html'


class UsuarioEstadoView(UsuarioGestionView, UpdateView):
    form_class = UsuarioEstadoForm
    http_method_names = ['post', 'options']


class TicketGestionView(GestionView):
    model = models.Ticket
    success_url = reverse_lazy('listado_tickets')

    def get_queryset(self):
        return tickets_visibles(self.request.user)


class TicketListView(TicketGestionView, ListView):
    template_name = 'sistema_tikets/gestion/tickets.html'

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            puede_editar=es_administrador(self.request.user), **kwargs
        )


class TicketCreateView(TicketGestionView, CreateView):
    template_name = 'sistema_tikets/gestion/formulario.html'
    extra_context = {'titulo': 'Crear ticket', 'ruta_listado': 'listado_tickets'}

    def get_form_class(self):
        return TicketAdminForm if es_administrador(self.request.user) else TicketForm

    def form_valid(self, form):
        if not es_administrador(self.request.user):
            form.instance.solicitante = self.request.user
            form.instance.asignado = self.request.user
        return super().form_valid(form)


class TicketUpdateView(TicketGestionView, UpdateView):
    admin_only = True
    form_class = TicketAdminForm
    template_name = 'sistema_tikets/gestion/formulario.html'
    extra_context = {'titulo': 'Editar ticket', 'ruta_listado': 'listado_tickets'}


class TicketDetailView(TicketGestionView, DetailView):
    template_name = 'sistema_tikets/gestion/ticket_detalle.html'


class TicketEstadoView(TicketGestionView, UpdateView):
    admin_only = True
    form_class = TicketEstadoForm
    http_method_names = ['post', 'options']
