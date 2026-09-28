from .models import SiteSettings


def site_settings(request):
    """Makes {{ site }} available in every template (logo, whatsapp, email, etc.)."""
    try:
        settings_obj = SiteSettings.load()
    except Exception:
        settings_obj = None
    return {'site': settings_obj}


def menu_services(request):
    from .models import ServiceSection
    return {'menu_services': ServiceSection.objects.filter(is_active=True)}
