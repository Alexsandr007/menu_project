from menu_app.models import Menu, MenuItem
from django.core.management.base import BaseCommand
from django.db import transaction
import random
import string

class Command(BaseCommand):
    help = 'Генерирует тестовые меню'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Очистить существующие данные перед созданием',
        )

    def __init__(self):
        super().__init__()
        self.menu_names = ['first menu', 'second menu', 'third menu', 'four menu']

    def generate_name(self, base_name, level, index):
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
        return f'{base_name}: level-{level} item-{index} {suffix}'

    @transaction.atomic
    def create_menu_structure(self, menu):
        level1 = []
        for i in range(4):
            item = MenuItem.objects.create(
                name=self.generate_name(menu.name, 1, i + 1),
                menu=menu,
                parent=None,
                url=''
            )
            level1.append(item)
        
        level2 = []
        for parent in level1:
            for i in range(4):
                item = MenuItem.objects.create(
                    name=self.generate_name(menu.name, 2, i + 1),
                    menu=menu,
                    parent=parent,
                    url=''
                )
                level2.append(item)
        
        level3 = []
        for parent in level2:
            for i in range(4):
                item = MenuItem.objects.create(
                    name=self.generate_name(menu.name, 3, i + 1),
                    menu=menu,
                    parent=parent,
                    url=''
                )
                level3.append(item)
        
        for parent in level3:
            for i in range(4):
                name = self.generate_name(menu.name, 4, i + 1)
                MenuItem.objects.create(
                    name=name,
                    menu=menu,
                    parent=parent,
                    url=f'/page/{name.replace(" ", "-").lower()}/'
                )
        
        return 4 + 16 + 64 + 256

    def handle(self, *args, **options):
        clear_flag = options['clear']
        
        self.stdout.write('Создание тестовых меню...')
        
        if clear_flag:
            self.stdout.write('Очистка существующих данных...')
            MenuItem.objects.all().delete()
            Menu.objects.all().delete()
        
        total_items = 0
        
        for menu_name in self.menu_names:
            if clear_flag:
                Menu.objects.filter(name=menu_name).delete()
                menu = Menu.objects.create(
                    name=menu_name,
                    description=f'Описание для {menu_name}'
                )
            else:
                menu, created = Menu.objects.get_or_create(
                    name=menu_name,
                    defaults={'description': f'Описание для {menu_name}'}
                )
                if not created:
                    menu.menu_items.all().delete()
                    self.stdout.write(f'Меню "{menu_name}" уже существует, очищаем и пересоздаем пункты')
            
            items_created = self.create_menu_structure(menu)
            total_items += items_created
            self.stdout.write(f'Создано меню: {menu_name} ({items_created} пунктов, 256 ссылок)')
        
        self.stdout.write(self.style.SUCCESS(
            f'Все меню обработаны успешно! Создано {total_items} пунктов меню.'
        ))