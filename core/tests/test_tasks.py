from unittest.mock import patch
from django.test import TestCase
from core.models import User

class TaskTest(TestCase):
    def setUp(self):
        User.objects.all().delete()
        self.valid_data = {
            "username":"teste123",
            "email":"teste@outlook.com",
            "password":"Senha123!", 
            "confirm_password":"Senha123!",
            "g-recaptcha-response":"PASSED"
        }
    @patch("core.forms.ReCaptchaField.validate")
    @patch('core.tasks.send_email_task.delay')
    def test_signup_sends_email(self, mock_task, mock_captcha):
        mock_captcha.return_value = True
        response = self.client.post('/signup/', data=self.valid_data)
        self.assertEqual(response.status_code, 302)
        mock_task.assert_called_once()
        self.assertTrue(User.objects.filter(username="teste123").exists())

    @patch("core.forms.ReCaptchaField.validate")
    @patch('core.tasks.send_email_task.delay')

    def test_signup_fails_doesnt_send_email(self, mock_task, mock_captcha):
        mock_captcha.return_value = True

        invalid_data = self.valid_data.copy()
        invalid_data["password"] = "123"
        invalid_data['confirm_password'] = '123'

        response = self.client.post("/signup/", data=invalid_data)
        mock_task.assert_not_called()

        self.assertFalse(User.objects.filter(username="teste123").exists())