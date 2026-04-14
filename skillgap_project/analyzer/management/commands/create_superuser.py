"""
Management command to create the superuser automatically.
Run this command to create the admin user with specified credentials.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Creates the superuser with specified credentials'

    def handle(self, *args, **options):
        username = 'ashwith'
        password = 'ashwith11'
        email = 'ashwith@gmail.com'

        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(
                username=username,
                email=email,
                password=password
            )
            self.stdout.write(self.style.SUCCESS(
                f'Successfully created superuser: {username}'
            ))
        else:
            user = User.objects.get(username=username)
            if not user.is_superuser:
                user.is_superuser = True
                user.is_staff = True
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(
                    f'Updated user {username} to superuser'
                ))
            else:
                self.stdout.write(self.style.WARNING(
                    f'Superuser {username} already exists'
                ))
        
        self.stdout.write(self.style.SUCCESS(
            f'Admin credentials - Username: {username}, Password: {password}'
        ))

