from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    Usuario,
    Departamento,
    Prioridad,
    Estado,
    Ticket,
    TicketComentario,
    TicketAdjunto,
)


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Sistema de tickets', {'fields': ('rol', 'habilitado')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Sistema de tickets', {'fields': ('rol', 'habilitado')}),
    )


admin.site.register(Departamento)
admin.site.register(Prioridad)
admin.site.register(Estado)
admin.site.register(Ticket)
admin.site.register(TicketComentario)
admin.site.register(TicketAdjunto)
