from django.test import TestCase, RequestFactory
from django.urls import reverse
from core.models import *
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone, translation
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.messages.middleware import MessageMiddleware
from django.conf import settings
from django.contrib.auth.models import AnonymousUser

class UserModelTests(TestCase):
    def test_user_created(self):
        fake_image = SimpleUploadedFile(
            name='test_image.jpg',
            content=b'fake_image_content',
            content_type='image/jpeg'
        )
        user = User.objects.create_user(
            username="testeteste",
            email="testeste@outlook.com",
            password="Testando123$",
            profile_picture=fake_image
        )
        self.assertEqual(str(user), "testeteste")
        self.assertIsInstance(user, User)
    
    def test_user_creation_with_default_picture(self):
        """Testa se user é criado com foto padrão"""
        user = User.objects.create_user(
            username="teste234",
            email="teste@icloud.com",
            password="Senhaforrte*()"
        )

        self.assertEqual(user.profile_picture.name, "profile_pictures/default.jpg")

    def  test_user_creation_with_custom_picture(self):
        """Testa criação com foto customizada"""
        fake_image = SimpleUploadedFile('test.jpg', b'content', content_type='image/jpeg')

        user = User.objects.create_user(
            username="teste234",
            email="teste@icloud.com",
            password="Senhaforrte*()",
            profile_picture=fake_image
        )
        
        self.assertTrue(user.profile_picture)
        self.assertNotEqual(user.profile_picture.name, 'profile_pictures/default.jpg')

    def test_email_is_unique(self):
        """Testa se email é único"""
        user = User.objects.create_user(
            username="teste234",
            email="teste@icloud.com",
            password="Senhaforrte*()",
        )

        with self.assertRaises(Exception):
            User.objects.create_user(username="user23", email="teste@icloud.com", password="SenhaForte#")


    def test_mark_password_changed(self):
        """Testa se marca data se mudança de senha"""
        user = User.objects.create_user(
            username="teste234",
            email="teste@icloud.com",
            password="Senhaforrte*()",
        )

        self.assertIsNone(user.last_password_change)

        user.mark_password_changed()
        user.refresh_from_db()

        self.assertIsNotNone(user.last_password_change)
        self.assertAlmostEqual(
            user.last_password_change,
            timezone.now(),
            delta=timezone.timedelta(seconds=5)
        )

    def test_unseen_notifications_count_zero(self):
        """Testa contagem de notificações não vistas"""
        user = User.objects.create_user(
            username="teste234",
            email="teste@icloud.com",
            password="Senhaforrte*()",
        )

        # Cria notificações
        notif1 = Notification.objects.create(title_pt="Notif 1", title_en="Notif 1")
        notif2 = Notification.objects.create(title_pt="Notif 2", title_en="Notif 2")
        notif3 = Notification.objects.create(title_pt="Notif 3", title_en="Notif 3")
        
        # Associa ao usuário
        UserNotification.objects.create(user=user, notification=notif1, seen=False)
        UserNotification.objects.create(user=user, notification=notif2, seen=False)
        UserNotification.objects.create(user=user, notification=notif3, seen=True)  # Essa foi vista
        
        # Deve ter 2 não vistas
        self.assertEqual(user.unseen_notifications_count(), 2)

    def test_mark_notification_as_seen(self):
        """Testa marcar notificação como vista"""

        user = User.objects.create_user(
            username="teste234",
            email="teste@icloud.com",
            password="Senhaforrte*()",
        )
        notif = Notification.objects.create(title_pt="Teste")

        user_notif = UserNotification.objects.create(user=user, notification=notif, seen=False)

        self.assertEqual(user.unseen_notifications_count(), 1)

        user_notif.seen = True
        user_notif.save()

        self.assertEqual(user.unseen_notifications_count(), 0)

class ProjectModelTests(TestCase):
    def test_no_projects_message(self):
        response = self.client.get(reverse("core:homepage"))
        self.assertContains(response,"Se você está vendo esta mensagem")

    def test_show_projects(self):
        fake_img = SimpleUploadedFile("test.jpg", b"content", content_type='image/jpeg')
        project = Project.objects.create(name_pt="Clinica", thumbnail=fake_img)
        response = self.client.get(reverse("core:homepage"))
        self.assertNotContains(response, "Se você está vendo esta mensagem")

    def test_project_creation(self):
        fake_image = SimpleUploadedFile(
            name='test_image.jpg',
            content=b'fake_image_content',
            content_type='image/jpeg'
        )
        
        project = Project.objects.create(
            name_pt="Meu Projeto",
            name_en="My Project",
            thumbnail=fake_image
        )
        
        self.assertEqual(str(project), "Meu Projeto")
        self.assertTrue(project.slug_pt)
        self.assertTrue(project.slug_en)

    def test_project_slug_auto_generation(self):
        """Testa se slug é gerado automaticamente"""
        fake_image = SimpleUploadedFile('test.jpg', b'content', content_type='image/jpeg')
        
        project = Project.objects.create(
            name_pt="Projeto Teste",
            name_en="Test Project",
            thumbnail=fake_image
        )
        
        self.assertEqual(project.slug_pt, "projeto-teste")
        self.assertEqual(project.slug_en, "test-project")

    def test_project_name_translated_pt(self):
        """Testa tradução do nome em PT"""
        from django.utils import translation
        
        fake_image = SimpleUploadedFile('test.jpg', b'content', content_type='image/jpeg')
        project = Project.objects.create(
            name_pt="Nome PT",
            name_en="Name EN",
            thumbnail=fake_image
        )
        
        with translation.override('pt-br'):
            self.assertEqual(project.name_translated, "Nome PT")

    def test_project_name_translated_en(self):
        """Testa tradução do nome em EN"""
        from django.utils import translation
        
        fake_image = SimpleUploadedFile('test.jpg', b'content', content_type='image/jpeg')
        project = Project.objects.create(
            name_pt="Nome PT",
            name_en="Name EN",
            thumbnail=fake_image
        )
        
        with translation.override('en'):
            self.assertEqual(project.name_translated, "Name EN")


class FeedbackModelTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
    def test_feedback_created(self):
        """Testa criação de feedback"""
        fake_img = SimpleUploadedFile("test.jpg", b"content", content_type='image/jpeg')
        project = Project.objects.create(name_pt="Clinica", thumbnail=fake_img)
        user = User.objects.create_user(
            username="teste234",
            email="teste@icloud.com",
            password="Senhaforrte*()"
        )
        feedback = Feedback.objects.create(user=user, project=project,content="Very Good", rating=5)

        self.assertEqual(str(feedback), "teste234 - Clinica 5")

    def test_feedback_appears_in_profile_page(self):
        fake_img = SimpleUploadedFile("test.jpg", b"content", content_type='image/jpeg')
        project = Project.objects.create(name_pt="Clinica", thumbnail=fake_img)
        user = User.objects.create_user(
            username="teste234",
            email="teste@icloud.com",
            password="Senhaforrte*()"
        )
        feedback = Feedback.objects.create(user=user, project=project,content="Very Good", rating=5)
        self.client.login(username="teste234",password="Senhaforrte*()")

        response = self.client.get(reverse("core:profile"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Very Good")

    def test_anonymous_feedback_creation(self):
        """Testa criação de feedback anônimo"""
        fake_img = SimpleUploadedFile("test.jpg", b"content", content_type='image/jpeg')
        project = Project.objects.create(name_pt="Clinica", thumbnail=fake_img)
        
        feedback = Feedback.objects.create(
            user=None,
            project=project,
            content="Very Good", 
            rating=5,
            anon_uuid="123-456"
        )
        
        self.assertIsNone(feedback.user)
        self.assertEqual(feedback.content, "Very Good")
        self.assertEqual(feedback.rating, 5)
        self.assertIn("Anonymous - Clinica 5", str(feedback))
        
        self.assertEqual(Feedback.objects.count(), 1)
        self.assertEqual(Feedback.objects.first().content, "Very Good")

    def test_anon_feedback_appears_in_profile_page_rf(self):
        fake_img = SimpleUploadedFile("test.jpg", b"content", content_type='image/jpeg')
        project = Project.objects.create(name_pt="Clinica", thumbnail=fake_img)

        feedback = Feedback.objects.create(
            user=None,
            project=project,
            content="Very Good",
            rating=5,
            anon_uuid="123-456"
        )

        url = reverse("core:profile")
        request = self.factory.get(url)

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session['anon_feedback_ids'] = [feedback.id]
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        request.COOKIES = {'visitor_id': feedback.anon_uuid}
        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        from core.views import profile
        response = profile(request)

        assert response.status_code == 200
        assert b"Very Good" in response.content

    def test_feedback_deleted_field_working(self):
        fake_img = SimpleUploadedFile("test.jpg", b"content", content_type='image/jpeg')
        project = Project.objects.create(name_pt="Clinica", thumbnail=fake_img)
        
        feedback = Feedback.objects.create(
            user=None, 
            project=project,
            content="Very Good", 
            rating=5,
            anon_uuid="123-456"
        )

        feedback.deleted = True
        feedback.refresh_from_db()

        response = self.client.get(reverse("core:profile"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Você ainda não publicou nenhum feedback")

class BugModelTest(TestCase):
    def test_bug_created(self):
        user = User.objects.create_user(
                username="teste234",
                email="teste@icloud.com",
                password="Senhaforrte*()"
            )
        bug = Bug.objects.create(user=user, content="Teste bug")
        self.assertEqual(str(bug), "Teste bug")

class CommentModelTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
    def test_comment_created(self):
        user = User.objects.create_user(
                username="teste234",
                email="teste@icloud.com",
                password="Senhaforrte*()"
            )
        
        comment = Comment.objects.create(user=user, content="Teste comment")
        self.assertEqual(str(comment), "Teste comment")


    def test_comment_appears_in_profile_page(self):
        user = User.objects.create_user(
                username="teste234",
                email="teste@icloud.com",
                password="Senhaforrte*()"
            )
        comment = Comment.objects.create(user=user, content="Very Good")
        self.client.login(username="teste234",password="Senhaforrte*()")

        response = self.client.get(reverse("core:profile"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Very Good")

    def test_anon_comment_appears_in_profile_page_rf(self):
        comment = Comment.objects.create(
            user=None,
            content="Very Good",
            anon_uuid="123-456"
        )

        url = reverse("core:profile")
        request = self.factory.get(url)

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session['anon_comment_ids'] = [comment.id]
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        request.COOKIES = {'visitor_id': comment.anon_uuid}
        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        from core.views import profile
        response = profile(request)

        assert response.status_code == 200
        assert b"Very Good" in response.content

    def test_feedback_deleted_field_working(self):
        user = User.objects.create_user(
            username="teste234",
            email="teste@icloud.com",
            password="Senhaforrte*()"
        )
            
        comment = Comment.objects.create(
                user=user,
                content="Very Good", 
                anon_uuid="123-456"
            )

        comment.deleted = True
        comment.refresh_from_db()

        response = self.client.get(reverse("core:profile"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Você ainda não publicou nenhum comentário")


class NotificationModelTests(TestCase):
    def test_notification_creation(self):
        """Testa criação de notificação"""
        notif = Notification.objects.create(
            title_pt="Título PT",
            title_en="Title EN",
            description_pt="Descrição PT",
            description_en="Description EN"
        )

        self.assertIn("Título PT", str(notif))
    
    def test_notification_title_translated_pt(self):
        """Testa tradução do título em PT"""
        notif = Notification.objects.create(
            title_pt="Título PT",
            title_en="Title EN"
        )
        
        with translation.override('pt'):
            self.assertEqual(notif.title_translated, "Título PT")

    def test_notification_title_translated_en(self):
        """Testa tradução do título em EN"""
        notif = Notification.objects.create(
            title_pt="Título PT",
            title_en="Title EN"
        )
        
        with translation.override('en'):
            self.assertEqual(notif.title_translated, "Title EN")

    def test_notification_description_translated(self):
        """Testa tradução da descrição"""
        notif = Notification.objects.create(
            description_pt="Descrição PT",
            description_en="Description EN"
        )
        
        with translation.override('pt'):
            self.assertEqual(notif.description_translated, "Descrição PT")
        
        with translation.override('en'):
            self.assertEqual(notif.description_translated, "Description EN")

