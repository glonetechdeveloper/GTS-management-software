"""Default clauses tailored to Glonetech Solutions (glonetechsolutions.com).

Contact: Abuja, Nigeria | glonetechsolutions@gmail.com | +234 806 699 8374
"""

CONTRACT_TYPES = [
    "Monthly Retainer Agreement",
    "Video Production Contract",
    "Brand Identity & Design Contract",
    "Social Media & Marketing Contract",
    "Campaign Launch Agreement",
    "Custom Project Contract",
]

DEFAULT_CLAUSES = [
    {
        "key": "scope",
        "title": "Scope of Services & Deliverables",
        "enabled": True,
        "body": (
            "Glonetech Solutions agrees to deliver the creative, media, video production, branding, "
            "or digital marketing services specifically itemized in this agreement. Any work requested "
            "outside the approved scope will be quoted separately and approved in writing before execution."
        ),
    },
    {
        "key": "delivery_timeline",
        "title": "Delivery Timeline & Milestones",
        "enabled": True,
        "body": (
            "Estimated delivery timelines commence upon receipt of both the required upfront deposit "
            "and all complete client briefs, brand assets, and approvals. Delays in client feedback "
            "or asset submission will extend the delivery schedule accordingly without penalty to Glonetech Solutions."
        ),
    },
    {
        "key": "payment_terms",
        "title": "Payment Terms & Schedule",
        "enabled": True,
        "body": (
            "Unless otherwise stated in the project schedule, a 70% upfront deposit is required before "
            "work commences, and the remaining 30% balance is due upon delivery of final approved assets "
            "and prior to release of unwatermarked source or master files. All quoted fees exclude applicable VAT."
        ),
    },
    {
        "key": "revisions",
        "title": "Revisions & Client Approvals",
        "enabled": True,
        "body": (
            "Each deliverable includes up to two (2) rounds of reasonable consolidated revisions within "
            "the original approved brief. Additional revision rounds, re-shoots, script changes after "
            "recording, or new creative directions will be billed at standard agency rates."
        ),
    },
    {
        "key": "client_assets",
        "title": "Client Campaign Data & Cooperation",
        "enabled": True,
        "body": (
            "The Client shall provide timely access to required brand guidelines, logos, marketing materials, "
            "and necessary platform permissions. The Client warrants that all supplied materials are legally "
            "owned or properly licensed for use in the campaign."
        ),
    },
    {
        "key": "privacy_confidentiality",
        "title": "Confidentiality & Data Privacy",
        "enabled": True,
        "body": (
            "In accordance with the Glonetech Solutions Privacy Policy, both parties agree to protect all "
            "confidential business records, communication logs, campaign parameters, and access credentials. "
            "Glonetech Solutions strictly adheres to a No-Spam and No-Sale policy and will never sell or rent "
            "client contact details or personal lists to third-party data brokers."
        ),
    },
    {
        "key": "tracking_platforms",
        "title": "Cookies, Tracking & Third-Party Platforms",
        "enabled": True,
        "body": (
            "Where digital marketing or performance campaigns are included, the Client acknowledges the use "
            "of third-party analytics, cookies, pixels, and tracking tags across platforms such as Google, "
            "Meta, TikTok, and LinkedIn. Glonetech Solutions is not responsible for platform policy changes, "
            "account reviews, or service outages outside its control."
        ),
    },
    {
        "key": "ip_ownership",
        "title": "Intellectual Property & Portfolio Rights",
        "enabled": True,
        "body": (
            "Upon receipt of full and final payment, ownership and usage rights for final approved deliverables "
            "transfer to the Client as agreed in the scope. Working project files, custom templates, and raw "
            "internal assets remain the property of Glonetech Solutions unless expressly purchased. "
            "Glonetech Solutions reserves the right to display completed work in its portfolio after public launch."
        ),
    },
    {
        "key": "termination",
        "title": "Termination & Cancellation",
        "enabled": True,
        "body": (
            "Either party may terminate this agreement with fourteen (14) days written notice. Upon termination, "
            "the Client shall pay for all work completed up to the effective termination date. Upfront deposits "
            "covering commenced production or reserved agency capacity are non-refundable."
        ),
    },
    {
        "key": "liability",
        "title": "Limitation of Liability & Force Majeure",
        "enabled": True,
        "body": (
            "Glonetech Solutions' total liability under this agreement shall not exceed the total fees actually "
            "paid by the Client for the specific deliverable in question. Neither party shall be liable for delays "
            "caused by events beyond reasonable control, including internet outages, third-party platform downtime, "
            "or force majeure events."
        ),
    },
    {
        "key": "governing_law",
        "title": "Governing Law & Dispute Resolution",
        "enabled": True,
        "body": (
            "This agreement shall be governed by and construed in accordance with the laws of the Federal Republic "
            "of Nigeria. Both parties agree to attempt good-faith resolution of any dispute before pursuing formal "
            "legal proceedings in Abuja, Nigeria."
        ),
    },
]
