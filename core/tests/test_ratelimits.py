from django.test import TestCase, RequestFactory, override_settings
from core.models import User
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.messages import get_messages
from core.utils.ratelimit_helper import check_rate_limit_user

@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class RateLimitTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username="teste1235",
            email="teste@gmail.com",
            password="Senhaforte123%"
        )
    
    def _make_request(self):
        """
        Cria um request fake só pra passar pra check_rate_limit_user,
        com suporte a messages.
        """
        request = self.factory.post("/fake-url/")
        request.user = self.user

        request.session = {}
        messages_storage = FallbackStorage(request)
        setattr(request, "_messages", messages_storage)

        return request
    
    def test_rate_limit_allows_until_limit(self):
            action = "email"
            limit = 3
            window = 60

            for i in range(limit):
                req = self._make_request()
                ok = check_rate_limit_user(req, self.user, action, limit, window)
                self.assertTrue(ok, f"Na tentativa {i+1}, ainda devia permitir")

    def test_rate_limit_blocks_after_limit(self):
        action = "email"
        limit = 3
        window = 60

        # Estoura o limite
        for _ in range(limit):
            req = self._make_request()
            check_rate_limit_user(req, self.user, action, limit, window)

        # Próxima deve bloquear
        req = self._make_request()
        ok = check_rate_limit_user(req, self.user, action, limit, window)
        self.assertFalse(ok)

        # E deve ter mandado uma mensagem de erro
        storage = get_messages(req)
        msgs = [m.message for m in storage]
        self.assertTrue(
            any("muitas vezes" in m for m in msgs),
            f"Esperava uma mensagem de rate limit, mas recebi: {msgs}",
        )