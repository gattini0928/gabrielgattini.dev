from django.db import models
from django.db.models import Q, UniqueConstraint
from django.contrib.auth.models import AbstractUser
from django.utils import translation
from django.utils.text import slugify
from django.shortcuts import get_object_or_404
from django.utils import timezone

class User(AbstractUser):
    email = models.EmailField(unique=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, default='profile_pictures/default.jpg')
    notifications = models.ManyToManyField("Notification", through='UserNotification', related_name="notified_users")
    last_password_change = models.DateTimeField(null=True, blank=True)

    def mark_password_changed(self):
        self.last_password_change = timezone.now()
        self.save(update_fields=["last_password_change"])

    def unseen_notifications_count(self):
        return self.user_notifications.filter(seen=False).count()

    def save(self, *args, **kwargs):
        if not self.profile_picture or self.profile_picture.name == '':
            self.profile_picture = 'profile_pictures/default.jpg'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username

class Project(models.Model):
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
        lang = translation.get_language()
        slug_field = 'slug_pt' if lang.startswith('pt') else 'slug_en'
        return get_object_or_404(cls, pk=project_id, **{slug_field:slug})

    def get_name(self, lang):
        if lang.startswith('pt'):
            return self.name_pt
        return  self.name_en

    def get_slug(self, lang):
        if lang.startswith('pt'):
            return self.slug_pt
        return  self.slug_en

    def get_description(self, lang):
        if lang.startswith("pt"):
            return self.description_pt
        return self.description_en

    @property
    def name_translated(self):
        lang = translation.get_language()
        return self.get_name(lang)

    @property
    def slug_translated(self):
        lang = translation.get_language()
        return self.get_slug(lang)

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

    def __str__(self):
        return self.name_pt

class Feedback(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(6)]
    rating = models.IntegerField(choices=RATING_CHOICES, null=True, blank=True, default=0)
    content = models.TextField(max_length=2000,null=False, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='feedbacks', blank=True, null=True)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='feedbacks')
    anon_uuid = models.CharField(max_length=36, null=True, blank=True, db_index=True)
    deleted = models.BooleanField(default=False)

    class Meta:
        constraints = [
            UniqueConstraint(fields=['user', 'project'], condition=Q(user__isnull=False, deleted=False) ,name="unique_feedback_user_project"),
            UniqueConstraint(fields=['anon_uuid', 'project'],
                             condition=Q(anon_uuid__isnull=False,deleted=False),
                             name='unique_feedback_anon_uuid_project'),
        ]

    def __str__(self):
        user_str = self.user.username if self.user else 'Anonymous'
        return f'{user_str} - {self.project.name} {self.rating}'

class Technology(models.Model):
    name = models.CharField(max_length=50)
    technology_img = models.TextField(default="No technologies")

    def __str__(self):
        return self.name

class Bug(models.Model):
    content = models.TextField(max_length=2000, blank=True, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='bugs', blank=True, null=True)

    def __str__(self):
        return self.content

class Comment(models.Model):
    content = models.TextField(max_length=2000, blank=True, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='comments', blank=True, null=True)
    anon_uuid = models.CharField(max_length=36, null=True, blank=True, db_index=True)
    deleted = models.BooleanField(default=False)

    def __str__(self):
        return self.content

class Notification(models.Model):
    title_pt = models.CharField(max_length=255, default="Sem título")
    title_en = models.CharField(max_length=255, default="No title")
    description_pt = models.TextField(default="Sem descrição")
    description_en = models.TextField(default="No description")
    created_at = models.DateTimeField(auto_now_add=True)
    link = models.CharField(max_length=255, blank=True, null=True)

    def get_title(self, lang):
        return self.title_pt if lang == "pt" else self.title_en
    
    def get_description(self, lang):
        return self.description_pt if lang == "pt" else self.description_en

    @property 
    def title_translated(self):
        lang = translation.get_language()
        return self.get_title(lang)
    
    @property 
    def description_translated(self):
        lang = translation.get_language()
        return self.get_description(lang)

    def __str__(self):
        return f"{self.title_pt}-{self.created_at}"

class UserNotification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_notifications")
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE)
    seen = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='blog_images/', blank=True, null=True)
    video_iframe = models.TextField(blank=True, null=False, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
