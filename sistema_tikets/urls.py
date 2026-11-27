from django.urls import path, include
from rest_framework import routers
from sistema_tikets import views

enrutador = routers.DefaultRouter()

enrutador.register(r'usuarios', views.UsuarioViewSet)
enrutador.register(r'departamentos', views.DepartamentoViewSet)
enrutador.register(r'prioridades', views.PrioridadViewSet)
enrutador.register(r'estados', views.EstadoViewSet)
enrutador.register(r'tickets', views.TicketViewSet)
enrutador.register(r'ticket-comentarios', views.TicketComentarioViewSet)
enrutador.register(r'ticket-adjuntos', views.TicketAdjuntoViewSet)

urlpatterns = [
    path('gestion/departamentos/', views.DepartamentoListView.as_view(), name='listado_departamentos'),
    path('gestion/departamentos/crear/', views.DepartamentoCreateView.as_view(), name='crear_departamento'),
    path('gestion/departamentos/<int:pk>/editar/', views.DepartamentoUpdateView.as_view(), name='editar_departamento'),
    path('gestion/departamentos/<int:pk>/detalle/', views.DepartamentoDetailView.as_view(), name='detalle_departamento'),
    path('gestion/departamentos/<int:pk>/cambiar_estado/', views.CambiarEstadoView.as_view(), name='cambiar_estado'),
    path('gestion/usuarios/', views.UsuarioListView.as_view(), name='listado_usuarios'),
    path('gestion/usuarios/crear/', views.UsuarioCreateView.as_view(), name='crear_usuario'),
    path('gestion/usuarios/<int:pk>/editar/', views.UsuarioUpdateView.as_view(), name='editar_usuario'),
    path('gestion/usuarios/<int:pk>/detalle/', views.UsuarioDetailView.as_view(), name='detalle_usuario'),
    path('gestion/usuarios/<int:pk>/cambiar_estado/', views.UsuarioEstadoView.as_view(), name='estado_usuario'),
    path('gestion/tickets/', views.TicketListView.as_view(), name='listado_tickets'),
    path('gestion/tickets/crear/', views.TicketCreateView.as_view(), name='crear_ticket'),
    path('gestion/tickets/<int:pk>/editar/', views.TicketUpdateView.as_view(), name='editar_ticket'),
    path('gestion/tickets/<int:pk>/detalle/', views.TicketDetailView.as_view(), name='detalle_ticket'),
    path('gestion/tickets/<int:pk>/cambiar_estado/', views.TicketEstadoView.as_view(), name='estado_ticket'),
    path('', include(enrutador.urls))
]
