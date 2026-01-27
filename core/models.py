from django.db import models
from django.db.models import Q, UniqueConstraint
from django.contrib.auth.models import AbstractUser
from django.utils import translation
from django.utils.text import slugify
from django.shortcuts import get_object_or_404
from django.utils import timezone
from core.validators import validate_image_file
from django.urls import reverse

# Criação de usuário customizado
class User(AbstractUser):
    email = models.EmailField(unique=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, default='profile_pictures/default.jpg', validators=[validate_image_file])

    # Relação ManyToMany com Notification usando o modelo intermediário UserNotification.
    # Permite registrar notificações por usuário e marcar se já foram vistas.
    notifications = models.ManyToManyField("Notification", through='UserNotification', related_name="notified_users")
    last_password_change = models.DateTimeField(null=True, blank=True)

    # Função helper para view de perfil, quando eu quiser atualizar
    # a mudança de senha e resetar o timer de 14 dias
    def mark_password_changed(self):
        self.last_password_change = timezone.now()
        self.save(update_fields=["last_password_change"])

    # Função usada para display no frontend - se False não aparece nada
    def unseen_notifications_count(self):
        return self.user_notifications.filter(seen=False).count()

    # Quando call .save() lidar com caso de não tiver foto perfil, 
    # adicionando um default
    def save(self, *args, **kwargs):
        if not self.profile_picture or self.profile_picture.name == '':
            self.profile_picture = 'profile_pictures/default.jpg'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username

class Project(models.Model):
    """
    Modelo Project adaptado para português e inglês.

    Campos com sufixo _pt e _en são usados para tradução dinâmica
    com LANGUAGE_CODE e registro no admin.

    - code_url: link para o código no GitHub.
    - technologies: ManyToMany com Technology, usado para exibir ícones/imagens
      das tecnologias no frontend.
    - frontend | backend | introduction: texto com embed do YouTube.
    - status: controla se no frontend aparece como "In Development"
      ou se mostra código e vídeos.
    """
    name_pt = models.CharField(max_length=150, default="Sem nome")
    name_en = models.CharField(max_length=150, default="No name")
    slug_pt = models.SlugField(unique=True, blank=True)
    slug_en= models.SlugField(unique=True, blank=True)
    thumbnail = models.ImageField(upload_to="thumbs/")
    description_pt = models.TextField(default='Sem descrição')
    description_en = models.TextField(default='No description')
    technologies = models.ManyToManyField("Technology", related_name='projects')
    code_url = models.URLField(null=True, blank=True)
    frontend = models.TextField(blank=True, null=False)
    backend = models.TextField(blank=True, null=False)
    introduction = models.TextField(blank=True, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.BooleanField(default=False)

    @classmethod
    def get_by_id_and_lang_slug(cls, project_id, slug):
        """
        Retorna o objeto pelo ID e pelo slug no idioma atual.

        - Se o idioma atual começar com 'pt', usa o campo 'slug_pt'.
        - Caso contrário, usa o campo 'slug_en'.

        Levanta Http404 se não encontrar.
        """
        lang = translation.get_language()
        slug_field = 'slug_pt' if lang.startswith('pt') else 'slug_en'
        return get_object_or_404(cls, pk=project_id, **{slug_field:slug})

    # método para pegar linguagem atual do nome do projeto
    def get_name(self, lang):
        if lang.startswith('pt'):
            return self.name_pt
        return  self.name_en

    # método para pegar a atual linguagem do slug do projeto
    def get_slug(self, lang):
        if lang.startswith('pt'):
            return self.slug_pt
        return  self.slug_en

    # método para pegar a atual linguagem do description do projeto
    def get_description(self, lang):
        if lang.startswith("pt"):
            return self.description_pt
        return self.description_en

    # metodo para retornar o nome traduzido conforme a linguagem
    @property
    def name_translated(self):
        lang = translation.get_language()
        return self.get_name(lang)

    # metodo para retornar o slug traduzido conforme a linguagem
    @property
    def slug_translated(self):
        lang = translation.get_language()
        return self.get_slug(lang)

    # metodo para retornar o description traduzido conforme a linguagem
    @property
    def description_translated(self):
        lang = translation.get_language()
        return self.get_description(lang) 

    def save(self, *args, **kwargs):
        if not self.slug_pt:
            self.slug_pt = slugify(self.name_pt)
        if not self.slug_en:
            self.slug_en = slugify(self.name_en)
        super().save(*args, **kwargs)

    # atualmente usado apenas para integração com testes - pt
    def get_absolute_url_pt(self):
        return reverse("core:project", kwargs={
            "project_id": self.id,
            "slug": self.slug_pt,
        })

    # atualmente usado apenas para integração com testes - en
    def get_absolute_url_en(self):
        return reverse("core:project", kwargs={
            "project_id": self.id,
            "slug": self.slug_en,
        })

    def get_absolute_url(self):
        return self.get_absolute_url_pt()

    def __str__(self):
        return self.name_pt

class Feedback(models.Model):
    """
    Campo de Feedback ligado a cada projeto

    - project: feedback para o projeto como ForeignKey
    - anon_uuid: Indetificador de id do visitante anônimo
    - deleted: Se deleted True pode fazer outro feedback para outro projeto
    """
    RATING_CHOICES = [(i, str(i)) for i in range(6)]
    rating = models.IntegerField(choices=RATING_CHOICES, null=True, blank=True, default=0)
    content = models.TextField(max_length=2000,null=False, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='feedbacks', blank=True, null=True)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='feedbacks')
    anon_uuid = models.CharField(max_length=36, null=True, blank=True, db_index=True)
    deleted = models.BooleanField(default=False)

    # Cada usuário, seja anônimo ou autenticado só pode fazer 1 feedback
    # por projeto
    class Meta:
        constraints = [
            UniqueConstraint(fields=['user', 'project'], condition=Q(user__isnull=False, deleted=False) ,name="unique_feedback_user_project"),
            UniqueConstraint(fields=['anon_uuid', 'project'],
                             condition=Q(anon_uuid__isnull=False,deleted=False),
                             name='unique_feedback_anon_uuid_project'),
        ]

    def __str__(self):
        user_str = self.user.username if self.user else 'Anonymous'
        return f'{user_str} - {self.project.name_pt} {self.rating}'

class Technology(models.Model):
    # Modelo apenas para registrar src de imagens no admin para linkar 
    # com o campo technologies do modelo Project
    name = models.CharField(max_length=50)
    technology_img = models.TextField(default="No technologies")

    def __str__(self):
        return self.name

class Bug(models.Model):
    # Modelo de report de bugs na página
    content = models.TextField(max_length=2000, blank=True, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='bugs', blank=True, null=True)

    def __str__(self):
        return self.content

class Comment(models.Model):
    """
    Modelo de comentário

    - anon_uuid: Indetificador de id do visitante anônimo
    - deleted: Aqui delete usado para display no frontend e controle de 3 dias
    """
    content = models.TextField(max_length=2000, blank=True, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='comments', blank=True, null=True)
    anon_uuid = models.CharField(max_length=36, null=True, blank=True, db_index=True)
    deleted = models.BooleanField(default=False)

    def __str__(self):
        return self.content

class Notification(models.Model):
    # Modelo de notificação para o usuário
    title_pt = models.CharField(max_length=255, default="Sem título")
    title_en = models.CharField(max_length=255, default="No title")
    description_pt = models.TextField(default="Sem descrição")
    description_en = models.TextField(default="No description")
    created_at = models.DateTimeField(auto_now_add=True)
    link = models.CharField(max_length=255, blank=True, null=True)

    # pegando titulo com linguagem atual
    def get_title(self, lang):
        return self.title_pt if lang == "pt" else self.title_en
    
    # pegando descrição com linguagem atual
    def get_description(self, lang):
        return self.description_pt if lang == "pt" else self.description_en

    # método usado para display  da linguagem do título correta no frontend
    @property 
    def title_translated(self):
        lang = translation.get_language()
        return self.get_title(lang)
    
    # método usado para display da linguagem da descrição correta no frontend
    @property 
    def description_translated(self):
        lang = translation.get_language()
        return self.get_description(lang)

    def __str__(self):
        return f"{self.title_pt}-{self.created_at}"

class UserNotification(models.Model):
    """
    - seen: Booleano para display de notificações não vistas no frontend
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_notifications")
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE)
    seen = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


