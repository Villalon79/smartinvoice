
# Importamos el módulo de administración de Django.
# Nos permite personalizar cómo se muestran y gestionan
# los modelos desde el panel de administración.
from django.contrib import admin

# Importamos el modelo Company, que representa las empresas
# almacenadas en nuestra base de datos.
from .models import Company


# Registramos el modelo Company en el administrador de Django
# y creamos una configuración personalizada para gestionarlo.
@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):

    # Columnas que aparecerán en el listado de empresas.
    # Así podremos consultar rápidamente sus datos principales.
    list_display = (
        "name",       # Nombre fiscal de la empresa.
        "tax_id",     # NIF/CIF de la empresa.
        "owner",      # Usuario propietario.
        "city",       # Ciudad donde está ubicada.
        "created_at", # Fecha en la que se registró.
    )

    # Campos que Django utilizará para realizar búsquedas.
    # owner__username permite buscar por el nombre de usuario
    # del propietario relacionado con la empresa.
    search_fields = (
        "name",
        "tax_id",
        "owner__username",
        "city",
    )

    # Filtros laterales para facilitar la consulta de empresas.
    # Permiten filtrar el listado por ubicación geográfica.
    list_filter = (
        "city",
        "province",
        "country",
    )
