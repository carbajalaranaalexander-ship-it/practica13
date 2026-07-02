"""
Throttle classes personalizadas para la API de Biblioteca.

Estrategia de dos niveles:
    - BurstRateThrottle:     protege contra ráfagas cortas (60 req/min)
    - SustainedRateThrottle: limita uso total diario (1000 req/day)

Ambas se aplican simultáneamente; la más restrictiva en cada momento prevalece.
Configuradas en settings.DEFAULT_THROTTLE_RATES para gestión centralizada.
"""

from rest_framework.throttling import UserRateThrottle, AnonRateThrottle


class BurstRateThrottle(UserRateThrottle):
    """
    Protección contra ráfagas cortas de peticiones.
    Scope: 'burst' → 60 req/min (configurado en settings.DEFAULT_THROTTLE_RATES)
    Aplica a usuarios autenticados.
    """
    scope = 'burst'


class SustainedRateThrottle(UserRateThrottle):
    """
    Limitación de uso sostenido a largo plazo.
    Scope: 'sustained' → 1000 req/day (configurado en settings.DEFAULT_THROTTLE_RATES)
    Aplica a usuarios autenticados.
    """
    scope = 'sustained'


class AnonBurstRateThrottle(AnonRateThrottle):
    """
    Protección de ráfagas para usuarios anónimos.
    Scope: 'anon' → 100 req/day (configurado en settings.DEFAULT_THROTTLE_RATES)
    """
    scope = 'anon'
