from django.core.management.base import BaseCommand

from invoices.models import Invoice, InvoiceItem, RecurringSchedule, ReminderLog, ReminderSetting

SEED_INVOICES = [
    {
        "code": "GTS-INV-2026-082",
        "client_id": "",
        "client_name": "Union Bank Nigeria",
        "contact_person": "Mr. Ejiro",
        "project": "UnionMobile 2.0 Onboarding How-To Video (1 Video)",
        "issue_date": "2026-10-26",
        "due_date": "2026-11-10",
        "payment_terms": "70% upfront, 30% on delivery",
        "currency": "NGN",
        "status": "Sent",
        "tax_rate": 7.5,
        "discount": 0,
        "bank_name": "GTBank",
        "account_name": "SAKA OLADIPUPO TEMILADE",
        "account_number": "0933264673",
        "notes": "Please reference the invoice number when making payment.\n70% upfront payment (NGN 978,250) is required before work commences. Remaining 30% (NGN 419,250) is due on delivery. Amounts include 7.5% VAT.",
        "items": [
            {
                "title": "UnionMobile 2.0 Onboarding How-To Video",
                "description": "Animated infographic instructional video with voice over, not exceeding 45 seconds.",
                "qty": 1,
                "rate": 1300000,
            }
        ],
    },
    {
        "code": "GTS-INV-2026-089",
        "client_id": "CLI-01",
        "client_name": "Northstar Coffee Co.",
        "contact_person": "Rachel Alvarez",
        "project": "Monthly Social Video Retainer",
        "issue_date": "2026-12-01",
        "due_date": "2026-12-20",
        "payment_terms": "Net 20",
        "currency": "USD",
        "status": "Paid",
        "tax_rate": 7.5,
        "discount": 0,
        "bank_name": "GTBank",
        "account_name": "SAKA OLADIPUPO TEMILADE",
        "account_number": "0933264673",
        "notes": "Thank you for your continued partnership.",
        "items": [
            {"title": "Monthly Social Video Retainer", "description": "8 short-form Reels with editing and captions.", "qty": 1, "rate": 6500},
            {"title": "Paid Ad Static Variations", "description": "12 resized creative variations for paid social.", "qty": 1, "rate": 2000},
        ],
    },
    {
        "code": "GTS-INV-2026-090",
        "client_id": "CLI-03",
        "client_name": "Harborline Logistics",
        "contact_person": "Marcus Chen",
        "project": "Monthly Brand & Content Retainer",
        "issue_date": "2026-11-28",
        "due_date": "2026-12-18",
        "payment_terms": "Net 15",
        "currency": "USD",
        "status": "Overdue",
        "tax_rate": 0,
        "discount": 0,
        "bank_name": "GTBank",
        "account_name": "SAKA OLADIPUPO TEMILADE",
        "account_number": "0933264673",
        "notes": "Please remit payment within 7 business days and reference the invoice number.",
        "items": [
            {"title": "Brand & Content Retainer", "description": "Monthly design and social content deliverables.", "qty": 1, "rate": 6800}
        ],
    },
    {
        "code": "GTS-INV-2026-091",
        "client_id": "CLI-02",
        "client_name": "Kora Health Labs",
        "contact_person": "Dr. Kenneth Obi",
        "project": "Q1 Clinic Launch Motion Package",
        "issue_date": "2026-12-15",
        "due_date": "2027-01-05",
        "payment_terms": "70% upfront, 30% on delivery",
        "currency": "USD",
        "status": "Sent",
        "tax_rate": 5,
        "discount": 250,
        "bank_name": "GTBank",
        "account_name": "SAKA OLADIPUPO TEMILADE",
        "account_number": "0933264673",
        "notes": "Includes Q1 clinic launch motion package.",
        "items": [
            {"title": "Explainer Motion Graphics", "description": "Two animated explainer cuts for web and social.", "qty": 2, "rate": 3200},
            {"title": "Brand Template System Update", "description": "Editable Figma and motion template pack.", "qty": 1, "rate": 2400},
        ],
    },
]

SEED_RECURRING = [
    {"code": "REC-01", "client_id": "CLI-01", "client_name": "Northstar Coffee Co.", "amount": 8500, "currency": "USD", "frequency": "Monthly", "next_run_date": "2027-01-01", "active": True},
    {"code": "REC-02", "client_id": "CLI-02", "client_name": "Kora Health Labs", "amount": 12000, "currency": "USD", "frequency": "Monthly", "next_run_date": "2027-01-01", "active": True},
    {"code": "REC-03", "client_id": "CLI-03", "client_name": "Harborline Logistics", "amount": 6800, "currency": "USD", "frequency": "Monthly", "next_run_date": "2027-01-05", "active": True},
]


class Command(BaseCommand):
    help = "Seed initial Glonetech Solutions invoices matching the branded PDF format."

    def handle(self, *args, **options):
        created = 0
        for row in SEED_INVOICES:
            data = dict(row)
            items = data.pop("items")
            code = data["code"]
            inv, is_new = Invoice.objects.get_or_create(code=code, defaults=data)
            if is_new:
                for it in items:
                    InvoiceItem.objects.create(invoice=inv, **it)
                created += 1

        for r in SEED_RECURRING:
            RecurringSchedule.objects.get_or_create(code=r["code"], defaults=r)

        ReminderSetting.objects.get_or_create(pk=1)
        if not ReminderLog.objects.exists():
            ReminderLog.objects.create(date="2026-12-25", invoice_id="GTS-INV-2026-090", rule="7 days overdue", status="Simulated Sent")
            ReminderLog.objects.create(date="2026-12-18", invoice_id="GTS-INV-2026-090", rule="On due date", status="Simulated Sent")

        self.stdout.write(self.style.SUCCESS(f"Seeded {created} new invoice(s) and recurring schedules."))
