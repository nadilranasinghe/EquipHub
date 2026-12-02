from django.core.management.base import BaseCommand
from django.db import transaction
from lending.models import Category, Equipment


class Command(BaseCommand):
    

    help = "Populate EquipHub with sample equipment data"

    @transaction.atomic
    def handle(self, *args, **options):

        sample_data = [
            (
                "Laptops",
                "Dell Latitude 5420",
                "Business laptop for programming and coursework.",
                5
            ),
            (
                "Laptops",
                "Lenovo ThinkPad T14",
                "Laptop suitable for software development.",
                4
            ),
            (
                "Laptops",
                "HP EliteBook 840",
                "Portable laptop for student assignments.",
                3
            ),
            (
                "Cameras",
                "Canon EOS Rebel T7",
                "Digital camera for photography projects.",
                3
            ),
            (
                "Cameras",
                "GoPro HERO12",
                "Action camera for video recording.",
                2
            ),
            (
                "Development Kits",
                "Arduino Uno R3",
                "Microcontroller board for embedded projects.",
                10
            ),
            (
                "Development Kits",
                "Raspberry Pi 4",
                "Single-board computer for development.",
                6
            ),
            (
                "Development Kits",
                "STM32 Discovery Kit",
                "Development board for embedded programming.",
                5
            ),
            (
                "Networking Equipment",
                "Cisco Network Switch",
                "Network switch for networking laboratories.",
                4
            ),
            (
                "Networking Equipment",
                "TP-Link Wireless Router",
                "Wireless router for networking experiments.",
                3
            ),
            (
                "Accessories",
                "Logitech Wireless Mouse",
                "Wireless mouse for student use.",
                8
            ),
            (
                "Accessories",
                "USB-C Docking Station",
                "Docking station for external peripherals.",
                0
            ),
        ]

        created_count = 0

        for category_name, name, description, quantity in sample_data:

            category, _ = Category.objects.get_or_create(
                name=category_name
            )

            equipment, created = Equipment.objects.get_or_create(
                name=name,
                category=category,
                defaults={
                    "description": description,
                    "total_quantity": quantity,
                    "available_quantity": quantity,
                }
            )

            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully created {created_count} equipment records."
            )
        )

        self.stdout.write(
            f"Total categories: {Category.objects.count()}"
        )

        self.stdout.write(
            f"Total equipment: {Equipment.objects.count()}"
        )
