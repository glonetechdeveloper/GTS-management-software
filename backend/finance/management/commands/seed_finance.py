from django.core.management.base import BaseCommand

from finance.models import MonthlyRevenue, Transaction

SEED_MONTHLY = [
    {"month": "Jul 2026", "sort_order": 1, "inflow": 38200, "outflow": 21400},
    {"month": "Aug 2026", "sort_order": 2, "inflow": 41600, "outflow": 22900},
    {"month": "Sep 2026", "sort_order": 3, "inflow": 34900, "outflow": 21800},
    {"month": "Oct 2026", "sort_order": 4, "inflow": 46800, "outflow": 24300},
    {"month": "Nov 2026", "sort_order": 5, "inflow": 52400, "outflow": 26100},
    {"month": "Dec 2026", "sort_order": 6, "inflow": 49200, "outflow": 25450},
]

SEED_TXNS = [
    {"code": "TXN-501", "date": "2026-12-27", "type": "Inflow", "category": "Retainer", "client_id": "CLI-02", "description": "Kora Health Labs December retainer", "amount": 12000, "deductible": False, "tax_tag": "Client Revenue"},
    {"code": "TXN-502", "date": "2026-12-24", "type": "Inflow", "category": "Retainer", "client_id": "CLI-01", "description": "Northstar Coffee Co. monthly retainer", "amount": 8500, "deductible": False, "tax_tag": "Client Revenue"},
    {"code": "TXN-503", "date": "2026-12-22", "type": "Outflow", "category": "Payroll", "client_id": "", "description": "Creative production contractor payouts", "amount": 16400, "deductible": True, "tax_tag": "Contractor Expense"},
    {"code": "TXN-504", "date": "2026-12-20", "type": "Inflow", "category": "Project", "client_id": "CLI-04", "description": "Solstice Apparel winter campaign shoot", "amount": 14500, "deductible": False, "tax_tag": "Project Revenue"},
    {"code": "TXN-505", "date": "2026-12-18", "type": "Outflow", "category": "Software", "client_id": "", "description": "Adobe Creative Cloud, Frame.io, Figma seats", "amount": 1850, "deductible": True, "tax_tag": "Software & Tools"},
    {"code": "TXN-506", "date": "2026-12-15", "type": "Inflow", "category": "Retainer", "client_id": "CLI-03", "description": "Harborline Logistics monthly retainer", "amount": 6800, "deductible": False, "tax_tag": "Client Revenue"},
    {"code": "TXN-507", "date": "2026-12-12", "type": "Outflow", "category": "Operations", "client_id": "", "description": "Cloud storage, accounting, and legal review", "amount": 2700, "deductible": True, "tax_tag": "Operating Overhead"},
    {"code": "TXN-508", "date": "2026-12-09", "type": "Inflow", "category": "Retainer", "client_id": "CLI-05", "description": "Meridian Home Studio monthly retainer", "amount": 5400, "deductible": False, "tax_tag": "Client Revenue"},
    {"code": "TXN-509", "date": "2026-12-06", "type": "Inflow", "category": "Client", "client_id": "CLI-01", "description": "Add-on holiday reel editing package", "amount": 2000, "deductible": False, "tax_tag": "Client Revenue"},
    {"code": "TXN-510", "date": "2026-12-04", "type": "Outflow", "category": "Project", "client_id": "CLI-04", "description": "Studio lighting rental and props", "amount": 4500, "deductible": True, "tax_tag": "Production Cost"},
]


class Command(BaseCommand):
    help = "Seed initial finance transactions and monthly revenue into PostgreSQL."

    def handle(self, *args, **options):
        for item in SEED_MONTHLY:
            MonthlyRevenue.objects.update_or_create(month=item["month"], defaults=item)

        created = 0
        for item in SEED_TXNS:
            code = item["code"]
            _, is_new = Transaction.objects.get_or_create(code=code, defaults=item)
            if is_new:
                created += 1

        self.stdout.write(
            self.style.SUCCESS(f"Seeded {len(SEED_MONTHLY)} monthly revenue rows and {created} new transaction(s).")
        )
