from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

from dojoApp.views import dashboard_view
from dojoApi import views as api_vistas
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard_view, name='home'),
    
    # Rutas de Autenticación Web
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),
    
    # Flujo de Recuperación de Contraseña
    path('reset_password/', 
        auth_views.PasswordResetView.as_view(template_name="registration/password_reset_form.html"), 
        name="reset_password"),
    path('reset_password_sent/', 
        auth_views.PasswordResetDoneView.as_view(template_name="registration/password_reset_done.html"), 
        name="password_reset_done"),
    path('reset/<uidb64>/<token>/', 
        auth_views.PasswordResetConfirmView.as_view(template_name="registration/password_reset_confirm.html"), 
        name="password_reset_confirm"),
    path('reset_password_complete/', 
        auth_views.PasswordResetCompleteView.as_view(template_name="registration/password_reset_complete.html"), 
        name="password_reset_complete"),
    
    # Rutas Web de las aplicaciones
    path('alumnos/', include('dojoApp.urls')),
    path('eventos/', include('eventosApp.urls')),

    # ==========================================
    # RUTAS API RESTFUL (Evaluación Sumativa 4)
    # ==========================================
    # Mantenedor 1: Alumnos
    path('api/alumnos/', api_vistas.alumno_lista, name='api_alumno_lista'),
    path('api/alumnos/<int:pk>/', api_vistas.alumno_detalle, name='api_alumno_detalle'),

    # Mantenedor 2: Eventos
    path('api/eventos/', api_vistas.evento_lista, name='api_evento_lista'),
    path('api/eventos/<int:pk>/', api_vistas.evento_detalle, name='api_evento_detalle'),

    # Transacción: Inscripciones
    path('api/inscripciones/', api_vistas.inscripcion_lista, name='api_inscripcion_lista'),
    path('api/inscripciones/<int:pk>/', api_vistas.inscripcion_detalle, name='api_inscripcion_detalle'),

    # Autenticación JWT
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Documentación Swagger / OpenAPI
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-docs'),
    path('api/swagger/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)