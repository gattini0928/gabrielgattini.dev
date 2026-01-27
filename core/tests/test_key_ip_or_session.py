from django.test import TestCase, RequestFactory
from django.contrib.sessions.middleware import SessionMiddleware
from core.utils.ratelimit_ip import key_ip_or_session, key_user_or_ip

def add_session_to_request(request):
    middleware = SessionMiddleware(lambda req: None)
    middleware.process_request(request)
    request.session.save()
    return request

class KeyIpOrSessionTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    # Nao tenho energia
    # def test_uses_ipware_ip_when_available(self):
    #     request = self.factory.post("/x/")
    #     add_session_to_request(request)

    #     # ipware lê de META. Normalmente ele olha X-Forwarded-For / X-Real-IP.
    #     request.META["HTTP_X_FORWARDED_FOR"] = "203.0.113.10"

    #     key = key_ip_or_session("group", request)
    #     self.assertEqual(key, "ip:203.0.113.10")

    def test_falls_back_to_remote_addr_when_no_ipware(self):
        request = self.factory.post("/x/")
        request.session = {}
        # sem X-Forwarded-For nem X-Real-IP
        request.META["REMOTE_ADDR"] = "1.2.3.4"

        key = key_ip_or_session("group", request)
        self.assertEqual(key, "ip:1.2.3.4")

    def test_uses_session_when_no_ip_and_no_remote(self):
        request = self.factory.post("/x/")
        # precisa de um objeto session fake com .session_key e .save()
        class DummySession(dict):
            session_key = None
            def save(self):
                # gera uma "session_key" fake
                self.session_key = "fake-session-key"

        request.session = DummySession()
        # sem REMOTE_ADDR
        key = key_ip_or_session("group", request)
        self.assertEqual(key, "session:fake-session-key")


class KeyUserOrIpTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_uses_user_when_authenticated(self):
        from django.contrib.auth import get_user_model
        User = get_user_model()

        user = User.objects.create_user(username="foo", password="bar")

        request = self.factory.post("/x/")
        request.user = user
        request.session = {}
        request.META["REMOTE_ADDR"] = "1.2.3.4"

        key = key_user_or_ip("group", request)
        self.assertEqual(key, f"user:{user.pk}")

    def test_uses_visitor_cookie_when_anonymous(self):
        request = self.factory.post("/x/")
        class DummyUser:
            is_authenticated = False
        request.user = DummyUser()
        request.session = {}
        request.META["REMOTE_ADDR"] = "1.2.3.4"
        request.COOKIES["visitor_id"] = "abcd-1234"

        key = key_user_or_ip("group", request)
        self.assertEqual(key, "visitor:abcd-1234")

    def test_falls_back_to_ip_or_session_when_no_user_no_visitor(self):
        request = self.factory.post("/x/")
        class DummyUser:
            is_authenticated = False
        request.user = DummyUser()

        # session dummy
        class DummySession(dict):
            session_key = None
            def save(self):
                self.session_key = "fake-session-key"
        request.session = DummySession()
        request.META["REMOTE_ADDR"] = "1.2.3.4"

        key = key_user_or_ip("group", request)
        # Nesse caso, como tem REMOTE_ADDR, deve cair em ip:1.2.3.4
        self.assertEqual(key, "ip:1.2.3.4")