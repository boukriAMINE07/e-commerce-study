from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Comment


@receiver(post_save, sender=Comment)
def notify_author_on_comment(sender, instance, created, **kwargs):
    if not created:
        return

    article = instance.article
    author = article.author

    if not author.email:
        return

    subject = f'New comment on your article: {article.title}'
    message = (
        f'Hi {author.get_full_name() or author.username},\n\n'
        f'{instance.author.username} commented on your article "{article.title}":\n\n'
        f'"{instance.content}"\n\n'
        f'View article: http://127.0.0.1:8000{article.get_absolute_url()}\n\n'
        f'- Blog Platform'
    )

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [author.email],
            fail_silently=True,
        )
    except Exception:
        pass
