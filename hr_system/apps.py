from django.apps import AppConfig


class HrSystemConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'hr_system'
    verbose_name = 'HR & Recruitment System'
    
    def ready(self):
        import hr_system.signals  # Import signals when app is ready
