from .browser import make_browser
from django.contrib.staticfiles.testing import StaticLiveServerTestCase

class BaseBrowser(StaticLiveServerTestCase):
    def setUp(self):
        self.browser = make_browser('--no-sandbox','--disable-dev-shm-usage','--disable-gpu')
        return super().setUp()
    
    def tearDown(self):
        self.browser.quit()
        return super().tearDown()