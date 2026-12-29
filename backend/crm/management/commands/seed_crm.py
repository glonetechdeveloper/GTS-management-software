from django.core.management.base import BaseCommand

from crm.models import Client, ClientNote, Lead

SEED_CLIENTS = [
    {
        "code": "CLI-01",
        "name": "Northstar Coffee Co.",
        "contact": "Rachel Alvarez",
        "email": "client@northstarcoffee.co",
        "phone": "+1 (415) 555-0148",
        "retainer_amount": 8500,
        "billing_cycle": "Monthly",
        "renewal_date": "2027-01-15",
        "status": "Active",
        "social_handles": "@northstarcoffee",
        "brand_kit_url": "https://drive.google.com/drive/folders/northstar-brand",
        "notes": [
            {"author": "Amara Mensah", "text": "Approved January seasonal brew campaign direction."},
            {"author": "Daniel Okafor", "text": "Renewal call scheduled for early January to discuss TikTok video volume."},
        ],
    },
    {
        "code": "CLI-02",
        "name": "Kora Health Labs",
        "contact": "Dr. Kenneth Obi",
        "email": "kenneth@korahealth.io",
        "phone": "+1 (212) 555-0192",
        "retainer_amount": 12000,
        "billing_cycle": "Monthly",
        "renewal_date": "2027-02-28",
        "status": "Active",
        "social_handles": "@korahealthlabs",
        "brand_kit_url": "https://www.figma.com/file/kora-health-system",
        "notes": [
            {"author": "Amara Mensah", "text": "Requested two extra explainer cuts for the Q1 clinic launch."}
        ],
    },
    {
        "code": "CLI-03",
        "name": "Harborline Logistics",
        "contact": "Marcus Chen",
        "email": "mchen@harborlinelogistics.com",
        "phone": "+1 (312) 555-0174",
        "retainer_amount": 6800,
        "billing_cycle": "Monthly",
        "renewal_date": "2027-01-08",
        "status": "Active",
        "social_handles": "@harborlinefreight",
        "brand_kit_url": "https://drive.google.com/drive/folders/harborline-assets",
        "notes": [
            {"author": "Daniel Okafor", "text": "Contract renewal reminder sent. Awaiting signed addendum."}
        ],
    },
    {
        "code": "CLI-04",
        "name": "Solstice Apparel",
        "contact": "Maya Patel",
        "email": "maya@solsticeapparel.com",
        "phone": "+1 (310) 555-0166",
        "retainer_amount": 9500,
        "billing_cycle": "Monthly",
        "renewal_date": "2027-03-31",
        "status": "Active",
        "social_handles": "@solsticewear",
        "brand_kit_url": "https://www.figma.com/file/solstice-lookbook",
        "notes": [],
    },
    {
        "code": "CLI-05",
        "name": "Meridian Home Studio",
        "contact": "Claire Dubois",
        "email": "claire@meridianhome.co",
        "phone": "+1 (646) 555-0131",
        "retainer_amount": 5400,
        "billing_cycle": "Monthly",
        "renewal_date": "2027-01-24",
        "status": "Active",
        "social_handles": "@meridianhomestudio",
        "brand_kit_url": "https://drive.google.com/drive/folders/meridian-kit",
        "notes": [],
    },
]

SEED_LEADS = [
    {"code": "LED-201", "company": "Verbena Skincare", "contact": "Sofia Rossi", "email": "sofia@verbenaskin.com", "source": "Instagram", "stage": "Proposal Sent", "value": 7500, "follow_up_date": "2027-01-02", "owner": "Amara Mensah"},
    {"code": "LED-202", "company": "Ridgeway Cycles", "contact": "Ethan Brooks", "email": "ethan@ridgewaycycles.com", "source": "LinkedIn", "stage": "Negotiation", "value": 14000, "follow_up_date": "2026-12-31", "owner": "Daniel Okafor"},
    {"code": "LED-203", "company": "Loomis Fintech", "contact": "Priya Nair", "email": "priya@loomisfin.io", "source": "Referral", "stage": "Contacted", "value": 11200, "follow_up_date": "2027-01-04", "owner": "Daniel Okafor"},
    {"code": "LED-204", "company": "Bayside Roasters", "contact": "Owen Kelly", "email": "owen@baysideroasters.co", "source": "TikTok", "stage": "Lead", "value": 4800, "follow_up_date": "2027-01-06", "owner": "Samuel Park"},
    {"code": "LED-205", "company": "Cedar & Oak Interiors", "contact": "Hannah Lee", "email": "hannah@cedaroak.design", "source": "Cold Email", "stage": "Closed-Won", "value": 6500, "follow_up_date": "2027-01-12", "owner": "Amara Mensah"},
    {"code": "LED-206", "company": "Atlas Outdoor Gear", "contact": "Victor Hugo", "email": "victor@atlasgear.co", "source": "LinkedIn", "stage": "Closed-Lost", "value": 9000, "follow_up_date": None, "owner": "Daniel Okafor"},
]


class Command(BaseCommand):
    help = "Seed initial CRM clients, notes, and leads into PostgreSQL."

    def handle(self, *args, **options):
        c_new = 0
        for row in SEED_CLIENTS:
            data = dict(row)
            notes = data.pop("notes", [])
            client, created = Client.objects.get_or_create(code=data["code"], defaults=data)
            if created:
                c_new += 1
                for n in notes:
                    ClientNote.objects.create(client=client, author=n["author"], text=n["text"])

        l_new = 0
        for row in SEED_LEADS:
            _, created = Lead.objects.get_or_create(code=row["code"], defaults=row)
            if created:
                l_new += 1

        self.stdout.write(self.style.SUCCESS(f"Seeded {c_new} new client(s) and {l_new} new lead(s)."))
