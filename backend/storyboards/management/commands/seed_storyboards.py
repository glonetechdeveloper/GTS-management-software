from django.core.management.base import BaseCommand

from storyboards.models import Storyboard, StoryboardFrame

SEED_BOARDS = [
    {
        "code": "STB-101",
        "title": "Northstar Seasonal Brew Launch Reel",
        "client_id": "CLI-01",
        "client_name": "Northstar Coffee Co.",
        "aspect_ratio": "9:16 Vertical",
        "total_runtime": "30s",
        "deliverable_type": "Organic Reel",
        "version": "v1.2",
        "status": "In Review",
        "creative_objective": "Stop the scroll in the first 2 seconds and drive winter brew pre-orders.",
        "target_cta": "Order yours at northstarcoffee.co",
        "frames": [
            {
                "sort_order": 0, "scene_number": "01", "timecode_range": "0:00 - 0:03", "duration_sec": 3,
                "pacing_marker": "Hook", "shot_size": "Extreme Close-Up", "camera_angle": "Top-Down / Flat Lay",
                "camera_movement": "Push-In / Dolly", "direction_arrow": "Slow Push-In",
                "framing_notes": "Center steaming espresso cup, clean negative space at top for bold headline.",
                "key_elements": "Espresso pour, roasted beans, warm wooden counter",
                "subject_action": "Barista pours velvety milk creating latte art in slow motion.",
                "motion_behavior": "Headline slams in from top with crisp ease-out.",
                "transition_out": "Whip-Pan",
                "ost_copy": "Your winter morning just got upgraded.",
                "ost_placement": "Top", "ost_style": "Bold white sans, subtle dark backing",
                "audio_vo": "Forget ordinary coffee this season.",
                "audio_sfx": "Steam hiss + subtle bass whoosh",
                "audio_music": "Warm lo-fi beat starts, low volume duck",
                "lighting_mood": "Golden morning window light, warm contrast",
                "wardrobe_props": "Ceramic matte cup, brass spoon, burlap sack",
                "asset_checklist": [{"label": "4K macro pour clip", "done": True}, {"label": "Brand logo SVG", "done": True}],
                "approved": True,
            },
            {
                "sort_order": 1, "scene_number": "02", "timecode_range": "0:03 - 0:09", "duration_sec": 6,
                "pacing_marker": "Solution", "shot_size": "Medium Shot", "camera_angle": "Eye-Level",
                "camera_movement": "Handheld", "direction_arrow": "Track Right",
                "framing_notes": "Keep talent centered away from right-hand Reels buttons.",
                "key_elements": "Smiling customer, seasonal sleeve cup, cafe window",
                "subject_action": "Customer takes first sip, eyes widen, nods subtly.",
                "motion_behavior": "Tasting notes chips slide in sequentially on left side.",
                "transition_out": "Match Cut",
                "ost_copy": "Spiced Cocoa • Toasted Hazelnut • Small Batch",
                "ost_placement": "Lower Third", "ost_style": "Teal highlight pill badges",
                "audio_vo": "Meet Northstar's small-batch Winter Blend, roasted fresh every week.",
                "audio_sfx": "Soft pop on each tasting note chip",
                "audio_music": "Beat opens up, upbeat tempo",
                "lighting_mood": "Bright cozy cafe interior",
                "wardrobe_props": "Knitted sweater, branded cup sleeve",
                "asset_checklist": [{"label": "Cafe B-roll pack", "done": True}, {"label": "VO recording v2", "done": False}],
                "approved": False,
            },
            {
                "sort_order": 2, "scene_number": "03", "timecode_range": "0:09 - 0:15", "duration_sec": 6,
                "pacing_marker": "CTA", "shot_size": "Close-Up", "camera_angle": "Eye-Level",
                "camera_movement": "Static", "direction_arrow": "Lock Frame",
                "framing_notes": "Bag centered on clean backdrop with logo lockup above.",
                "key_elements": "Coffee bag hero packshot, URL badge",
                "subject_action": "Product card settles gently into final lockup.",
                "motion_behavior": "Logo scales cleanly from 95% to 100%, CTA button fades in.",
                "transition_out": "Cut",
                "ost_copy": "Order now at northstarcoffee.co",
                "ost_placement": "Center", "ost_style": "High-contrast brand CTA card",
                "audio_vo": "Tap the link and taste the season.",
                "audio_sfx": "Clean chime hit on logo lockup",
                "audio_music": "Final beat resolve and fade out",
                "lighting_mood": "Crisp studio product lighting",
                "wardrobe_props": "250g seasonal coffee bag",
                "asset_checklist": [{"label": "Studio packshot PNG", "done": True}],
                "approved": False,
            },
        ],
    },
    {
        "code": "STB-102",
        "title": "Kora Health Clinic Explainer",
        "client_id": "CLI-02",
        "client_name": "Kora Health Labs",
        "aspect_ratio": "16:9 Landscape",
        "total_runtime": "60s",
        "deliverable_type": "Explainer Video",
        "version": "v1.0",
        "status": "Draft",
        "creative_objective": "Explain the 3-step patient booking flow clearly for web landing page.",
        "target_cta": "Book your appointment today",
        "frames": [
            {
                "sort_order": 0, "scene_number": "01", "timecode_range": "0:00 - 0:08", "duration_sec": 8,
                "pacing_marker": "Problem", "shot_size": "Wide Shot", "camera_angle": "Eye-Level",
                "camera_movement": "Pull-Out", "direction_arrow": "Zoom Out",
                "framing_notes": "Split screen showing long wait times vs. calm phone screen.",
                "key_elements": "Animated clinic icon, clock graphic, smartphone UI",
                "subject_action": "Calendar pages flip rapidly until Kora app card clears them.",
                "motion_behavior": "Clean vector morph with smooth spring easing.",
                "transition_out": "Swipe",
                "ost_copy": "Skip the waiting room lines.",
                "ost_placement": "Center", "ost_style": "Clean modern sans, dark charcoal on white",
                "audio_vo": "Booking healthcare shouldn't take all afternoon.",
                "audio_sfx": "Clock tick fading into soft chime",
                "audio_music": "Light corporate ambient pad",
                "lighting_mood": "Clean bright flat motion palette",
                "wardrobe_props": "Figma UI screens, vector icons",
                "asset_checklist": [{"label": "Kora app mockups", "done": True}, {"label": "Voiceover talent brief", "done": False}],
                "approved": False,
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Seed sample agency storyboards matching the Universal Storyboard Specification."

    def handle(self, *args, **options):
        created = 0
        for row in SEED_BOARDS:
            data = dict(row)
            frames = data.pop("frames", [])
            sb, is_new = Storyboard.objects.get_or_create(code=data["code"], defaults=data)
            if is_new:
                created += 1
                for fr in frames:
                    StoryboardFrame.objects.create(storyboard=sb, **fr)
        self.stdout.write(self.style.SUCCESS(f"Seeded {created} new storyboard(s)."))
