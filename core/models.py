from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    email = models.EmailField(unique=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True, default='profile_pictures/default.jpg')
    notifications = models.ManyToManyField("Notification", through='UserNotification', related_name="notified_users")

    def unseen_notifications_count(self):
        return self.notifications_link.filter(seen=False).count()

    def __str__(self):
        return self.username

class Project(models.Model):
    name = models.CharField(max_length=150)
    thumbnail = models.ImageField(upload_to="thumbs/")
    description = models.TextField(max_length=500)
    technologies = models.ManyToManyField("Technology", related_name='projects')
    code_url = models.URLField(null=True, blank=True)
    frontend = models.TextField(blank=True, null=True)  # pode armazenar o embed do YouTube
    backend = models.TextField(blank=True, null=True)  # pode armazenar o embed do YouTube
    introduction = models.TextField(blank=True, null=True)  # pode armazenar o embed do YouTube
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.BooleanField(default=False)

    def __str__(self):
        return self.name

class Feedback(models.Model):
    class Meta:
        unique_together = ('user', 'project')

    RATING_CHOICES = [(i, str(i)) for i in range(6)]

    rating = models.IntegerField(choices=RATING_CHOICES, null=True, blank=True, default=0)
    content = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='feedbacks', blank=True, null=True)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='feedbacks')

    def __str__(self):
        return f"{self.user.username} - {self.project.name} ({self.rating})"

class Technology(models.Model):
    name = models.CharField(max_length=50)
    technology_img = models.TextField(default="No technologies")

    def __str__(self):
        return self.name

class Bug(models.Model):
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='bugs', blank=True, null=True)

    def __str__(self):
        return self.content

class Comment(models.Model):
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='comments', blank=True, null=True)

    def __str__(self):
        return self.content


class Notification(models.Model):
    title = models.CharField()
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    link = models.CharField(max_length=255, blank=True, null=True)

    # Preciso chamar essa função cada vez que eu criar no admin a notificação
    def set_unseen_notifications(self):
        for user in User.objects.all():
            user.unseen_notifications += 1
            user.save()
        self.save()

    def __str__(self):
        return f"{self.title}-{self.created_at}"

class UserNotification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_notifications")
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE)
    seen = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='blog_images/', blank=True, null=True)
    video_iframe = models.TextField(blank=True, null=True)  # pode armazenar o embed do YouTube
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
