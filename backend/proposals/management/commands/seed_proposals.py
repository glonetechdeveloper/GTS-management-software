from django.core.management.base import BaseCommand

from proposals.clauses import DEFAULT_CLAUSES
from proposals.models import ProposalDocument

SEED_DOCS = [
    {
        "code": "PRP-301",
        "doc_type": "Proposal",
        "contract_type": "Monthly Retainer Agreement",
        "title": "Q1 TikTok & Reels Production Retainer",
        "client_id": "CLI-01",
        "client_name": "Northstar Coffee Co.",
        "contact_person": "Rachel Alvarez",
        "client_email": "client@northstarcoffee.co",
        "value": 9200,
        "currency": "USD",
        "payment_terms": "70% upfront, 30% on delivery",
        "delivery_timeline": "Monthly rolling cadence (10 reels per month)",
        "effective_date": "2027-01-01",
        "valid_until": "2027-01-15",
        "status": "Approved",
        "signature_status": "Signed",
        "font_family": "Times New Roman",
        "font_size": 14,
        "scope": (
            "Glonetech Solutions proposes a monthly short-form video production retainer covering "
            "concept scripting, editing, color grading, motion captions, and archive management "
            "tailored to TikTok and Instagram Reels."
        ),
        "deliverables": (
            "- 10 short-form edited vertical videos (9:16) per month\n"
            "- Monthly creative direction and scripting call\n"
            "- Two rounds of consolidated revisions per deliverable\n"
            "- Organized cloud archive of final exports"
        ),
        "notes": "Proposal approved by client. Ready for invoicing.",
        "clauses": [c for c in DEFAULT_CLAUSES if c["key"] in ("scope", "delivery_timeline", "payment_terms", "revisions", "privacy_confidentiality")],
    },
    {
        "code": "CNT-302",
        "doc_type": "Contract",
        "contract_type": "Video Production Contract",
        "title": "Brand Launch Video Suite Agreement",
        "client_id": "CLI-02",
        "client_name": "Kora Health Labs",
        "contact_person": "Dr. Kenneth Obi",
        "client_email": "kenneth@korahealth.io",
        "value": 15800,
        "currency": "USD",
        "payment_terms": "70% upfront, 30% on delivery",
        "delivery_timeline": "21 business days from upfront deposit and brief approval",
        "effective_date": "2027-01-05",
        "valid_until": "2027-01-20",
        "status": "Sent",
        "signature_status": "Awaiting Signature",
        "font_family": "Times New Roman",
        "font_size": 14,
        "scope": (
            "Full concept development, storyboard frames, 90-second hero anthem video, three "
            "15-second paid cutdowns, and captioning formatted for web and social platforms."
        ),
        "deliverables": (
            "- 1 x 90-second hero anthem video (16:9 and 9:16)\n"
            "- 3 x 15-second paid social cutdowns\n"
            "- Subtitle SRT files and compressed web masters"
        ),
        "notes": "Includes standard Glonetech Solutions privacy, IP, and Nigerian governing law clauses.",
        "clauses": DEFAULT_CLAUSES,
    },
]


class Command(BaseCommand):
    help = "Seed sample Glonetech Solutions proposal and contract documents."

    def handle(self, *args, **options):
        created = 0
        for row in SEED_DOCS:
            code = row["code"]
            _, is_new = ProposalDocument.objects.get_or_create(code=code, defaults=row)
            if is_new:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {created} new proposal/contract document(s)."))
