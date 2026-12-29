/* Glonetech Solutions: Centralized Mock Data & Configuration
 * Attached to window.App to avoid ES module CORS issues on local static servers.
 * Note: All visible copy avoids double hyphens, em-dashes, and en-dashes.
 */
(function () {
  window.App = window.App || {};

  App.config = {
    appName: "Glonetech Solutions",
    baseCurrency: "USD",
    currencyKey: "glonetech_currency",
    currencySymbol: "$",
    currencyLocale: "en-US",
    currencies: {
      USD: { code: "USD", symbol: "$", label: "USD ($)", locale: "en-US", rateFromUsd: 1 },
      NGN: { code: "NGN", symbol: "₦", label: "NGN (₦)", locale: "en-NG", rateFromUsd: 1600 },
      GBP: { code: "GBP", symbol: "£", label: "GBP (£)", locale: "en-GB", rateFromUsd: 0.79 },
      CAD: { code: "CAD", symbol: "C$", label: "CAD (C$)", locale: "en-CA", rateFromUsd: 1.38 }
    },
    storageKey: "glonetech_db_v1",
    sidebarKey: "glonetech_sidebar_collapsed",
    activeRoleKey: "glonetech_active_role",
    sessionKey: "glonetech_session_user",
    accessTokenKey: "glonetech_access_token",
    refreshTokenKey: "glonetech_refresh_token",
    apiBaseUrl: "http://127.0.0.1:8000/api",
    useBackendAuth: true // Connected to live Django JWT backend backed by Supabase PostgreSQL
  };

  var ROLE_PERMISSIONS = {
    "Super Admin": {
      can_view_finance: true,
      can_edit_finance: true,
      can_manage_invoices: true,
      can_assign_tasks: true,
      can_assign_to_admins: true,
      can_approve_deliverables: true,
      can_edit_crm: true,
      can_delete_leads: true,
      can_manage_dam: true,
      can_create_users: true,
      can_view_audit_logs: true
    },
    "Manager": {
      can_view_finance: true,
      can_edit_finance: false,
      can_manage_invoices: true,
      can_assign_tasks: true,
      can_assign_to_admins: false,
      can_approve_deliverables: true,
      can_edit_crm: true,
      can_delete_leads: false,
      can_manage_dam: true,
      can_create_users: false,
      can_view_audit_logs: false
    },
    "Team Member": {
      can_view_finance: false,
      can_edit_finance: false,
      can_manage_invoices: false,
      can_assign_tasks: false,
      can_approve_deliverables: false,
      can_edit_crm: false,
      can_delete_leads: false,
      can_manage_dam: true,
      can_create_users: false,
      can_view_audit_logs: false
    },
    "New Intake": {
      can_view_finance: false,
      can_edit_finance: false,
      can_manage_invoices: false,
      can_assign_tasks: false,
      can_approve_deliverables: false,
      can_edit_crm: true,
      can_delete_leads: false,
      can_manage_dam: false,
      can_create_users: false,
      can_view_audit_logs: false
    },
    "Client": {
      can_view_finance: false,
      can_edit_finance: false,
      can_manage_invoices: false,
      can_assign_tasks: false,
      can_approve_deliverables: false,
      can_edit_crm: false,
      can_delete_leads: false,
      can_manage_dam: false,
      can_create_users: false,
      can_view_audit_logs: false
    }
  };

  function buildSeedData() {
    return {
      rolePermissions: JSON.parse(JSON.stringify(ROLE_PERMISSIONS)),
      users: [
        {
          id: "USR-101",
          name: "Daniel Okafor",
          email: "admin@glonetech.agency",
          password: "Password123!",
          role: "Super Admin",
          title: "Agency Director",
          status: "Active",
          forceReset: false,
          weeklyCapacity: 40,
          onTimeRate: 96,
          avgRevisions: 1.2,
          initials: "DO"
        },
        {
          id: "USR-102",
          name: "Amara Mensah",
          email: "manager@glonetech.agency",
          password: "Password123!",
          role: "Manager",
          title: "Creative Producer",
          status: "Active",
          forceReset: false,
          weeklyCapacity: 40,
          onTimeRate: 94,
          avgRevisions: 1.5,
          initials: "AM"
        },
        {
          id: "USR-103",
          name: "Tunde Adeyemi",
          email: "member@glonetech.agency",
          password: "Password123!",
          role: "Team Member",
          title: "Senior Video Editor",
          status: "Active",
          forceReset: false,
          weeklyCapacity: 40,
          onTimeRate: 89,
          avgRevisions: 2.1,
          initials: "TA"
        },
        {
          id: "USR-104",
          name: "Chloe Bennett",
          email: "chloe@glonetech.agency",
          password: "Password123!",
          role: "Team Member",
          title: "Brand Designer",
          status: "Active",
          forceReset: false,
          weeklyCapacity: 35,
          onTimeRate: 97,
          avgRevisions: 1.1,
          initials: "CB"
        },
        {
          id: "USR-105",
          name: "Samuel Park",
          email: "intake@glonetech.agency",
          password: "TempPass2026!",
          role: "New Intake",
          title: "Account Coordinator",
          status: "Pending Reset",
          forceReset: true,
          weeklyCapacity: 35,
          onTimeRate: 91,
          avgRevisions: 1.8,
          initials: "SP"
        },
        {
          id: "USR-106",
          name: "Rachel Alvarez",
          email: "client@northstarcoffee.co",
          password: "Password123!",
          role: "Client",
          title: "Marketing Director, Northstar Coffee",
          clientId: "CLI-01",
          status: "Active",
          forceReset: false,
          weeklyCapacity: 0,
          onTimeRate: 100,
          avgRevisions: 0,
          initials: "RA"
        }
      ],
      clients: [
        {
          id: "CLI-01",
          name: "Northstar Coffee Co.",
          contact: "Rachel Alvarez",
          email: "client@northstarcoffee.co",
          phone: "+1 (415) 555-0148",
          retainerAmount: 8500,
          billingCycle: "Monthly",
          renewalDate: "2027-01-15",
          status: "Active",
          socialHandles: "@northstarcoffee",
          brandKitUrl: "https://drive.google.com/drive/folders/northstar-brand",
          notes: [
            { id: "NOTE-1", date: "2026-12-22", author: "Amara Mensah", text: "Approved January seasonal brew campaign direction." },
            { id: "NOTE-2", date: "2026-12-10", author: "Daniel Okafor", text: "Renewal call scheduled for early January to discuss TikTok video volume." }
          ]
        },
        {
          id: "CLI-02",
          name: "Kora Health Labs",
          contact: "Dr. Kenneth Obi",
          email: "kenneth@korahealth.io",
          phone: "+1 (212) 555-0192",
          retainerAmount: 12000,
          billingCycle: "Monthly",
          renewalDate: "2027-02-28",
          status: "Active",
          socialHandles: "@korahealthlabs",
          brandKitUrl: "https://www.figma.com/file/kora-health-system",
          notes: [
            { id: "NOTE-3", date: "2026-12-19", author: "Amara Mensah", text: "Requested two extra explainer cuts for the Q1 clinic launch." }
          ]
        },
        {
          id: "CLI-03",
          name: "Harborline Logistics",
          contact: "Marcus Chen",
          email: "mchen@harborlinelogistics.com",
          phone: "+1 (312) 555-0174",
          retainerAmount: 6800,
          billingCycle: "Monthly",
          renewalDate: "2027-01-08",
          status: "Active",
          socialHandles: "@harborlinefreight",
          brandKitUrl: "https://drive.google.com/drive/folders/harborline-assets",
          notes: [
            { id: "NOTE-4", date: "2026-12-18", author: "Daniel Okafor", text: "Contract renewal reminder sent. Awaiting signed addendum." }
          ]
        },
        {
          id: "CLI-04",
          name: "Solstice Apparel",
          contact: "Maya Patel",
          email: "maya@solsticeapparel.com",
          phone: "+1 (310) 555-0166",
          retainerAmount: 9500,
          billingCycle: "Monthly",
          renewalDate: "2027-03-31",
          status: "Active",
          socialHandles: "@solsticewear",
          brandKitUrl: "https://www.figma.com/file/solstice-lookbook",
          notes: []
        },
        {
          id: "CLI-05",
          name: "Meridian Home Studio",
          contact: "Claire Dubois",
          email: "claire@meridianhome.co",
          phone: "+1 (646) 555-0131",
          retainerAmount: 5400,
          billingCycle: "Monthly",
          renewalDate: "2027-01-24",
          status: "Active",
          socialHandles: "@meridianhomestudio",
          brandKitUrl: "https://drive.google.com/drive/folders/meridian-kit",
          notes: []
        }
      ],
      leads: [
        {
          id: "LED-201",
          company: "Verbena Skincare",
          contact: "Sofia Rossi",
          email: "sofia@verbenaskin.com",
          source: "Instagram",
          stage: "Proposal Sent",
          value: 7500,
          followUpDate: "2027-01-02",
          owner: "Amara Mensah"
        },
        {
          id: "LED-202",
          company: "Ridgeway Cycles",
          contact: "Ethan Brooks",
          email: "ethan@ridgewaycycles.com",
          source: "LinkedIn",
          stage: "Negotiation",
          value: 14000,
          followUpDate: "2026-12-31",
          owner: "Daniel Okafor"
        },
        {
          id: "LED-203",
          company: "Loomis Fintech",
          contact: "Priya Nair",
          email: "priya@loomisfin.io",
          source: "Referral",
          stage: "Contacted",
          value: 11200,
          followUpDate: "2027-01-04",
          owner: "Daniel Okafor"
        },
        {
          id: "LED-204",
          company: "Bayside Roasters",
          contact: "Owen Kelly",
          email: "owen@baysideroasters.co",
          source: "TikTok",
          stage: "Lead",
          value: 4800,
          followUpDate: "2027-01-06",
          owner: "Samuel Park"
        },
        {
          id: "LED-205",
          company: "Cedar & Oak Interiors",
          contact: "Hannah Lee",
          email: "hannah@cedaroak.design",
          source: "Cold Email",
          stage: "Closed-Won",
          value: 6500,
          followUpDate: "2027-01-12",
          owner: "Amara Mensah"
        },
        {
          id: "LED-206",
          company: "Atlas Outdoor Gear",
          contact: "Victor Hugo",
          email: "victor@atlasgear.co",
          source: "LinkedIn",
          stage: "Closed-Lost",
          value: 9000,
          followUpDate: "N/A",
          owner: "Daniel Okafor"
        }
      ],
      monthlyRevenue: [
        { month: "Jul 2026", inflow: 38200, outflow: 21400 },
        { month: "Aug 2026", inflow: 41600, outflow: 22900 },
        { month: "Sep 2026", inflow: 34900, outflow: 21800 },
        { month: "Oct 2026", inflow: 46800, outflow: 24300 },
        { month: "Nov 2026", inflow: 52400, outflow: 26100 },
        { month: "Dec 2026", inflow: 49200, outflow: 25450 }
      ],
      transactions: [
        { id: "TXN-501", date: "2026-12-27", type: "Inflow", category: "Retainer", clientId: "CLI-02", description: "Kora Health Labs December retainer", amount: 12000, deductible: false, taxTag: "Client Revenue" },
        { id: "TXN-502", date: "2026-12-24", type: "Inflow", category: "Retainer", clientId: "CLI-01", description: "Northstar Coffee Co. monthly retainer", amount: 8500, deductible: false, taxTag: "Client Revenue" },
        { id: "TXN-503", date: "2026-12-22", type: "Outflow", category: "Payroll", clientId: "", description: "Creative production contractor payouts", amount: 16400, deductible: true, taxTag: "Contractor Expense" },
        { id: "TXN-504", date: "2026-12-20", type: "Inflow", category: "Project", clientId: "CLI-04", description: "Solstice Apparel winter campaign shoot", amount: 14500, deductible: false, taxTag: "Project Revenue" },
        { id: "TXN-505", date: "2026-12-18", type: "Outflow", category: "Software", clientId: "", description: "Adobe Creative Cloud, Frame.io, Figma seats", amount: 1850, deductible: true, taxTag: "Software & Tools" },
        { id: "TXN-506", date: "2026-12-15", type: "Inflow", category: "Retainer", clientId: "CLI-03", description: "Harborline Logistics monthly retainer", amount: 6800, deductible: false, taxTag: "Client Revenue" },
        { id: "TXN-507", date: "2026-12-12", type: "Outflow", category: "Operations", clientId: "", description: "Cloud storage, accounting, and legal review", amount: 2700, deductible: true, taxTag: "Operating Overhead" },
        { id: "TXN-508", date: "2026-12-09", type: "Inflow", category: "Retainer", clientId: "CLI-05", description: "Meridian Home Studio monthly retainer", amount: 5400, deductible: false, taxTag: "Client Revenue" },
        { id: "TXN-509", date: "2026-12-06", type: "Inflow", category: "Client", clientId: "CLI-01", description: "Add-on holiday reel editing package", amount: 2000, deductible: false, taxTag: "Client Revenue" },
        { id: "TXN-510", date: "2026-12-04", type: "Outflow", category: "Project", clientId: "CLI-04", description: "Studio lighting rental and props", amount: 4500, deductible: true, taxTag: "Production Cost" }
      ],
      invoices: [
        {
          id: "INV-2026-089",
          clientId: "CLI-01",
          clientName: "Northstar Coffee Co.",
          issueDate: "2026-12-01",
          dueDate: "2026-12-20",
          status: "Paid",
          taxRate: 7.5,
          discount: 0,
          notes: "Thank you for your continued partnership.",
          items: [
            { description: "Monthly Social Video Retainer (8 Reels)", qty: 1, rate: 6500 },
            { description: "Paid Ad Static Variations (12 assets)", qty: 1, rate: 2000 }
          ]
        },
        {
          id: "INV-2026-090",
          clientId: "CLI-03",
          clientName: "Harborline Logistics",
          issueDate: "2026-11-28",
          dueDate: "2026-12-18",
          status: "Overdue",
          taxRate: 0,
          discount: 0,
          notes: "Please remit via ACH transfer within 7 business days.",
          items: [
            { description: "Monthly Brand & Content Retainer", qty: 1, rate: 6800 }
          ]
        },
        {
          id: "INV-2026-091",
          clientId: "CLI-02",
          clientName: "Kora Health Labs",
          issueDate: "2026-12-15",
          dueDate: "2027-01-05",
          status: "Sent",
          taxRate: 5,
          discount: 250,
          notes: "Includes Q1 clinic launch motion package.",
          items: [
            { description: "Explainer Motion Graphics (2 cuts)", qty: 2, rate: 3200 },
            { description: "Brand Template System Update", qty: 1, rate: 2400 }
          ]
        },
        {
          id: "INV-2026-092",
          clientId: "CLI-04",
          clientName: "Solstice Apparel",
          issueDate: "2026-12-22",
          dueDate: "2027-01-10",
          status: "Viewed",
          taxRate: 0,
          discount: 0,
          notes: "Net 15 terms from invoice date.",
          items: [
            { description: "Winter Lookbook Retainer", qty: 1, rate: 9500 }
          ]
        },
        {
          id: "INV-2026-093",
          clientId: "CLI-05",
          clientName: "Meridian Home Studio",
          issueDate: "2026-12-28",
          dueDate: "2027-01-15",
          status: "Draft",
          taxRate: 0,
          discount: 0,
          notes: "Draft queued for January billing cycle.",
          items: [
            { description: "Interior Photography Retouching", qty: 1, rate: 3400 },
            { description: "Pinterest & Instagram Scheduling Pack", qty: 1, rate: 2000 }
          ]
        }
      ],
      recurringSchedules: [
        { id: "REC-01", clientId: "CLI-01", clientName: "Northstar Coffee Co.", amount: 8500, frequency: "Monthly", nextRunDate: "2027-01-01", active: true },
        { id: "REC-02", clientId: "CLI-02", clientName: "Kora Health Labs", amount: 12000, frequency: "Monthly", nextRunDate: "2027-01-01", active: true },
        { id: "REC-03", clientId: "CLI-03", clientName: "Harborline Logistics", amount: 6800, frequency: "Monthly", nextRunDate: "2027-01-05", active: true },
        { id: "REC-04", clientId: "CLI-04", clientName: "Solstice Apparel", amount: 9500, frequency: "Monthly", nextRunDate: "2027-01-10", active: true },
        { id: "REC-05", clientId: "CLI-05", clientName: "Meridian Home Studio", amount: 5400, frequency: "Monthly", nextRunDate: "2027-01-15", active: false }
      ],
      proposals: [
        {
          id: "PRP-301",
          title: "Q1 TikTok & Reels Production Retainer",
          clientId: "CLI-01",
          clientName: "Northstar Coffee Co.",
          value: 9200,
          status: "Approved",
          signatureStatus: "Signed",
          updatedDate: "2026-12-21",
          scope: "Includes 10 short-form edited videos per month, monthly creative scripting call, raw footage archive management, and two revision rounds per deliverable."
        },
        {
          id: "PRP-302",
          title: "Brand Launch Video Suite",
          clientId: "CLI-02",
          clientName: "Kora Health Labs",
          value: 15800,
          status: "Sent",
          signatureStatus: "Awaiting Signature",
          updatedDate: "2026-12-26",
          scope: "Full concept development, storyboard frames, 90-second hero anthem video, three 15-second paid cutdowns, and captioning for social platforms."
        },
        {
          id: "PRP-303",
          title: "Freight Operations Case Study Series",
          clientId: "CLI-03",
          clientName: "Harborline Logistics",
          value: 7400,
          status: "Draft",
          signatureStatus: "Not Sent",
          updatedDate: "2026-12-27",
          scope: "Three customer case study PDF layouts, matching LinkedIn carousel templates, and executive summary deck redesign."
        }
      ],
      tasks: [
        {
          id: "TSK-401",
          title: "January Seasonal Brew Reels (Batch 1)",
          clientId: "CLI-01",
          assigneeId: "USR-103",
          status: "Client Review",
          priority: "High",
          dueDate: "2026-12-30",
          internalApproved: true,
          revisions: 1,
          hoursLogged: 9.5,
          subtasks: [
            { id: "ST-1", label: "Assemble rough cut sequence", done: true },
            { id: "ST-2", label: "Color grade to brand LUT", done: true },
            { id: "ST-3", label: "Add captions and audio mix", done: true }
          ],
          links: [
            { label: "Frame.io Cut v2", url: "https://frame.io" },
            { label: "Google Drive Raw", url: "https://drive.google.com" }
          ],
          comments: ["Manager approved internally on Dec 28. Sent to client portal."]
        },
        {
          id: "TSK-402",
          title: "Q1 Clinic Launch Explainer Script",
          clientId: "CLI-02",
          assigneeId: "USR-102",
          status: "Internal Review",
          priority: "Urgent",
          dueDate: "2026-12-31",
          internalApproved: false,
          revisions: 0,
          hoursLogged: 6.0,
          subtasks: [
            { id: "ST-4", label: "Confirm key medical claims", done: true },
            { id: "ST-5", label: "Finalize voiceover pacing", done: false }
          ],
          links: [
            { label: "Figma Storyboard", url: "https://figma.com" }
          ],
          comments: []
        },
        {
          id: "TSK-403",
          title: "Winter Lookbook Carousel Templates",
          clientId: "CLI-04",
          assigneeId: "USR-104",
          status: "In Progress",
          priority: "Medium",
          dueDate: "2027-01-03",
          internalApproved: false,
          revisions: 1,
          hoursLogged: 11.0,
          subtasks: [
            { id: "ST-6", label: "Create 4:5 grid masters", done: true },
            { id: "ST-7", label: "Export editable Figma components", done: false }
          ],
          links: [
            { label: "Figma Lookbook", url: "https://figma.com" }
          ],
          comments: []
        },
        {
          id: "TSK-404",
          title: "Annual Logistics Deck Refresh",
          clientId: "CLI-03",
          assigneeId: "USR-104",
          status: "To Do",
          priority: "Medium",
          dueDate: "2027-01-06",
          internalApproved: false,
          revisions: 0,
          hoursLogged: 2.0,
          subtasks: [
            { id: "ST-8", label: "Collect Q4 shipping metrics", done: false }
          ],
          links: [],
          comments: []
        },
        {
          id: "TSK-405",
          title: "Holiday Promo Teaser Final Export",
          clientId: "CLI-01",
          assigneeId: "USR-103",
          status: "Approved",
          priority: "Low",
          dueDate: "2026-12-23",
          internalApproved: true,
          revisions: 2,
          hoursLogged: 7.5,
          subtasks: [
            { id: "ST-9", label: "Export 9:16 and 16:9 masters", done: true }
          ],
          links: [
            { label: "Final Drive Export", url: "https://drive.google.com" }
          ],
          comments: ["Approved by Rachel Alvarez."]
        },
        {
          id: "TSK-406",
          title: "Showroom Photo Retouching Batch",
          clientId: "CLI-05",
          assigneeId: "USR-103",
          status: "Completed",
          priority: "Low",
          dueDate: "2026-12-20",
          internalApproved: true,
          revisions: 0,
          hoursLogged: 5.0,
          subtasks: [
            { id: "ST-10", label: "Color balance 24 hero images", done: true }
          ],
          links: [
            { label: "Retouched Archive", url: "https://drive.google.com" }
          ],
          comments: []
        }
      ],
      assets: [
        { id: "AST-701", title: "Northstar Primary Brand Guidelines", clientId: "CLI-01", category: "Brand Kits", format: "PDF", version: "v3.2", uploadDate: "2026-11-18", url: "https://drive.google.com/northstar-guide" },
        { id: "AST-702", title: "Northstar Seasonal Brew Reels Master", clientId: "CLI-01", category: "Final Exports", format: "MP4", version: "v2.0", uploadDate: "2026-12-28", url: "https://frame.io/northstar-reels" },
        { id: "AST-703", title: "Kora Health Icon & Logo Pack", clientId: "CLI-02", category: "Logos", format: "SVG", version: "v1.4", uploadDate: "2026-12-04", url: "https://figma.com/kora-logos" },
        { id: "AST-704", title: "Solstice Studio Shoot Raw Footage", clientId: "CLI-04", category: "Raw Footage", format: "MOV", version: "v1.0", uploadDate: "2026-12-16", url: "https://drive.google.com/solstice-raw" },
        { id: "AST-705", title: "Harborline Annual Deck Source File", clientId: "CLI-03", category: "Working Files", format: "FIG", version: "v1.1", uploadDate: "2026-12-20", url: "https://figma.com/harborline-deck" },
        { id: "AST-706", title: "Meridian Showroom Final Stills", clientId: "CLI-05", category: "Final Exports", format: "ZIP", version: "v1.0", uploadDate: "2026-12-21", url: "https://drive.google.com/meridian-stills" }
      ],
      auditLogs: [
        { id: "AUD-901", timestamp: "2026-12-29 14:22", user: "Daniel Okafor", action: "User Login", module: "Auth", detail: "Signed in to workspace." },
        { id: "AUD-902", timestamp: "2026-12-28 17:05", user: "Amara Mensah", action: "Internal Approval", module: "Projects", detail: "Approved TSK-401 for client portal review." },
        { id: "AUD-903", timestamp: "2026-12-27 11:40", user: "Daniel Okafor", action: "Transaction Added", module: "Finance", detail: "Logged TXN-501 ($12,000 inflow from Kora Health Labs)." },
        { id: "AUD-904", timestamp: "2026-12-26 16:12", user: "Amara Mensah", action: "Proposal Sent", module: "Proposals", detail: "Sent PRP-302 to Kora Health Labs." },
        { id: "AUD-905", timestamp: "2026-12-22 09:30", user: "Daniel Okafor", action: "Invoice Created", module: "Invoices", detail: "Generated INV-2026-092 for Solstice Apparel." }
      ],
      notifications: [
        { id: "NTF-1", title: "Invoice INV-2026-090 is overdue", time: "2 hours ago", read: false },
        { id: "NTF-2", title: "Harborline Logistics contract renews Jan 8", time: "5 hours ago", read: false },
        { id: "NTF-3", title: "TSK-402 is waiting for internal approval", time: "Yesterday", read: false }
      ],
      reminderSettings: {
        threeDaysBefore: true,
        onDueDate: true,
        sevenDaysOverdue: true
      },
      reminderLog: [
        { id: "REM-1", date: "2026-12-25", invoiceId: "INV-2026-090", rule: "7 days overdue", status: "Simulated Sent" },
        { id: "REM-2", date: "2026-12-18", invoiceId: "INV-2026-090", rule: "On due date", status: "Simulated Sent" }
      ]
    };
  }

  App.getSeedData = buildSeedData;
})();
