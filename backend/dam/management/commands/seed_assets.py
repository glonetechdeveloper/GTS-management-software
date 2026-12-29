from django.core.management.base import BaseCommand

from dam.models import Asset

SEED_ASSETS = [
    {"code": "AST-701", "title": "Northstar Primary Brand Guidelines", "client_id": "CLI-01", "category": "Brand Kits", "format": "PDF", "version": "v3.2", "url": "https://drive.google.com/northstar-guide"},
    {"code": "AST-702", "title": "Northstar Seasonal Brew Reels Master", "client_id": "CLI-01", "category": "Final Exports", "format": "MP4", "version": "v2.0", "url": "https://frame.io/northstar-reels"},
    {"code": "AST-703", "title": "Kora Health Icon & Logo Pack", "client_id": "CLI-02", "category": "Logos", "format": "SVG", "version": "v1.4", "url": "https://figma.com/kora-logos"},
    {"code": "AST-704", "title": "Solstice Studio Shoot Raw Footage", "client_id": "CLI-04", "category": "Raw Footage", "format": "MOV", "version": "v1.0", "url": "https://drive.google.com/solstice-raw"},
    {"code": "AST-705", "title": "Harborline Annual Deck Source File", "client_id": "CLI-03", "category": "Working Files", "format": "FIG", "version": "v1.1", "url": "https://figma.com/harborline-deck"},
    {"code": "AST-706", "title": "Meridian Showroom Final Stills", "client_id": "CLI-05", "category": "Final Exports", "format": "ZIP", "version": "v1.0", "url": "https://drive.google.com/meridian-stills"},
]


class Command(BaseCommand):
    help = "Seed initial Digital Asset Library items into PostgreSQL."

    def handle(self, *args, **options):
        created = 0
        for row in SEED_ASSETS:
            _, is_new = Asset.objects.get_or_create(code=row["code"], defaults=row)
            if is_new:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {created} new asset(s)."))
