from django.core.management.base import BaseCommand

from users.models import UserProfile


class Command(BaseCommand):
    help = "Create sample test users (and an admin) for demos / grading."

    SAMPLE_USERS = [
        {
            "username": "rahim",
            "full_name": "Rahim Ahmed",
            "email": "rahim@example.com",
            "phone_number": "+8801712345678",
            "password": "TestPass123!",
        },
        {
            "username": "karim",
            "full_name": "Karim Hasan",
            "email": "karim@example.com",
            "phone_number": "+8801812345678",
            "password": "TestPass123!",
        },
    ]

    def handle(self, *args, **options):
        for data in self.SAMPLE_USERS:
            user, created = UserProfile.objects.get_or_create(
                username=data["username"],
                defaults={
                    "full_name": data["full_name"],
                    "email": data["email"],
                    "phone_number": data["phone_number"],
                },
            )
            if created:
                user.set_password(data["password"])
                user.save()
                self.stdout.write(self.style.SUCCESS(f"Created user: {user.username}"))
            else:
                self.stdout.write(f"User already exists: {user.username}")

        # Convenience superuser for the admin dashboard.
        if not UserProfile.objects.filter(username="admin").exists():
            admin = UserProfile.objects.create_superuser(
                username="admin",
                email="admin@example.com",
                password="AdminPass123!",
                full_name="Site Admin",
            )
            self.stdout.write(self.style.SUCCESS(f"Created superuser: {admin.username} / AdminPass123!"))
        else:
            self.stdout.write("Superuser 'admin' already exists.")

        self.stdout.write(self.style.SUCCESS("Done seeding users."))
