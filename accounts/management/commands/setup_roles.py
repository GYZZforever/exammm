from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group


class Command(BaseCommand):
    help = 'Создаёт группы admin, manager, client (удобно для учебного стенда).'

    def handle(self, *args, **options):
        for name in ('admin', 'manager', 'client'):
            group, created = Group.objects.get_or_create(name=name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Группа «{name}» создана.'))
            else:
                self.stdout.write(f'Группа «{name}» уже есть.')
