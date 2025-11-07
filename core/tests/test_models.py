from django.test import TestCase
from django.urls import reverse
from core.models import *
from django.core.files.uploadedfile import SimpleUploadedFile

class CoreModelsTests(TestCase):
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
