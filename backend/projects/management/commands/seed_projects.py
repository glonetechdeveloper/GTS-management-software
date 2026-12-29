from django.core.management.base import BaseCommand

from accounts.models import RolePermission, User, UserRole
from projects.models import Task, TaskComment, TaskLink, TaskSubtask

SEED_TASKS = [
    {
        "code": "TSK-401",
        "title": "January Seasonal Brew Reels (Batch 1)",
        "description": "Edit and color grade 4 vertical reels for the January brew launch campaign.",
        "client_id": "CLI-01",
        "assignee_email": "member@glonetech.agency",
        "assigned_by_email": "manager@glonetech.agency",
        "status": "Client Review",
        "priority": "High",
        "due_date": "2026-12-30",
        "internal_approved": True,
        "revisions": 1,
        "hours_logged": 9.5,
        "handover_note": "Uploaded cut v2 with brand captions to Frame.io.",
        "subtasks": [
            {"label": "Assemble rough cut sequence", "done": True},
            {"label": "Color grade to brand LUT", "done": True},
            {"label": "Add captions and audio mix", "done": True},
        ],
        "links": [
            {"label": "Frame.io Cut v2", "url": "https://frame.io"},
            {"label": "Google Drive Raw", "url": "https://drive.google.com"},
        ],
        "comments": [
            {"author": "Amara Mensah", "text": "Approved internally. Ready for client review."},
        ],
    },
    {
        "code": "TSK-402",
        "title": "Q1 Clinic Launch Explainer Script",
        "description": "Finalize 60-second voiceover script and align storyboard beats with medical claims.",
        "client_id": "CLI-02",
        "assignee_email": "manager@glonetech.agency",
        "assigned_by_email": "admin@glonetech.agency",
        "status": "Internal Review",
        "priority": "Urgent",
        "due_date": "2026-12-31",
        "internal_approved": False,
        "revisions": 0,
        "hours_logged": 6.0,
        "subtasks": [
            {"label": "Confirm key medical claims", "done": True},
            {"label": "Finalize voiceover pacing", "done": False},
        ],
        "links": [{"label": "Figma Storyboard", "url": "https://figma.com"}],
        "comments": [],
    },
    {
        "code": "TSK-403",
        "title": "Winter Lookbook Carousel Templates",
        "description": "Design reusable 4:5 carousel components for Instagram and LinkedIn.",
        "client_id": "CLI-04",
        "assignee_email": "chloe@glonetech.agency",
        "assigned_by_email": "manager@glonetech.agency",
        "status": "In Progress",
        "priority": "Medium",
        "due_date": "2027-01-03",
        "internal_approved": False,
        "revisions": 1,
        "hours_logged": 11.0,
        "subtasks": [
            {"label": "Create 4:5 grid masters", "done": True},
            {"label": "Export editable Figma components", "done": False},
        ],
        "links": [{"label": "Figma Lookbook", "url": "https://figma.com"}],
        "comments": [],
    },
    {
        "code": "TSK-404",
        "title": "Annual Logistics Deck Refresh",
        "description": "Refresh executive slide deck with updated Q4 freight volume charts.",
        "client_id": "CLI-03",
        "assignee_email": "chloe@glonetech.agency",
        "assigned_by_email": "admin@glonetech.agency",
        "status": "To Do",
        "priority": "Medium",
        "due_date": "2027-01-06",
        "internal_approved": False,
        "revisions": 0,
        "hours_logged": 2.0,
        "subtasks": [{"label": "Collect Q4 shipping metrics", "done": False}],
        "links": [],
        "comments": [],
    },
    {
        "code": "TSK-405",
        "title": "Holiday Promo Teaser Final Export",
        "description": "Export 9:16 and 16:9 final masters with licensed audio stems.",
        "client_id": "CLI-01",
        "assignee_email": "member@glonetech.agency",
        "assigned_by_email": "manager@glonetech.agency",
        "status": "Approved",
        "priority": "Low",
        "due_date": "2026-12-23",
        "internal_approved": True,
        "revisions": 2,
        "hours_logged": 7.5,
        "subtasks": [{"label": "Export 9:16 and 16:9 masters", "done": True}],
        "links": [{"label": "Final Drive Export", "url": "https://drive.google.com"}],
        "comments": [{"author": "Rachel Alvarez", "text": "Approved for launch."}],
    },
    {
        "code": "TSK-406",
        "title": "Showroom Photo Retouching Batch",
        "description": "Color balance and retouch 24 showroom hero stills.",
        "client_id": "CLI-05",
        "assignee_email": "member@glonetech.agency",
        "assigned_by_email": "manager@glonetech.agency",
        "status": "Completed",
        "priority": "Low",
        "due_date": "2026-12-20",
        "internal_approved": True,
        "revisions": 0,
        "hours_logged": 5.0,
        "subtasks": [{"label": "Color balance 24 hero images", "done": True}],
        "links": [{"label": "Retouched Archive", "url": "https://drive.google.com"}],
        "comments": [],
    },
]


class Command(BaseCommand):
    help = "Seed tasks and ensure can_assign_to_admins RBAC defaults."

    def handle(self, *args, **options):
        RolePermission.objects.filter(role=UserRole.SUPER_ADMIN).update(can_assign_to_admins=True)
        RolePermission.objects.exclude(role=UserRole.SUPER_ADMIN).update(can_assign_to_admins=False)

        created = 0
        for row in SEED_TASKS:
            data = dict(row)
            subtasks = data.pop("subtasks", [])
            links = data.pop("links", [])
            comments = data.pop("comments", [])
            assignee_email = data.pop("assignee_email", None)
            assigned_by_email = data.pop("assigned_by_email", None)

            data["assignee"] = User.objects.filter(email=assignee_email).first()
            data["assigned_by"] = User.objects.filter(email=assigned_by_email).first()

            task, is_new = Task.objects.get_or_create(code=data["code"], defaults=data)
            if is_new:
                created += 1
                for st in subtasks:
                    TaskSubtask.objects.create(task=task, **st)
                for lk in links:
                    TaskLink.objects.create(task=task, **lk)
                for cm in comments:
                    TaskComment.objects.create(task=task, **cm)

        self.stdout.write(self.style.SUCCESS(f"Seeded {created} new task(s) and updated can_assign_to_admins defaults."))
