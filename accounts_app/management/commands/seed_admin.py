from django.core.management.base import BaseCommand
from accounts_app.models import User
import bcrypt


class Command(BaseCommand):
    help = 'Create the default admin user'

    def handle(self, *args, **kwargs):
        if User.objects.filter(email='admin@bookhub.com').exists():
            self.stdout.write(self.style.WARNING('Admin user already exists.'))
            return

        hashed = bcrypt.hashpw('admin123456'.encode(), bcrypt.gensalt()).decode()
        User.objects.create(
            first_name='Admin',
            last_name='User',
            email='admin@bookhub.com',
            password=hashed,
            role='admin',
        )
        self.stdout.write(self.style.SUCCESS('Admin user created — email: admin@bookhub.com / password: admin123456'))
