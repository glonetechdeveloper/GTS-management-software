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
    apiBaseUrl: "https://glonetech-api.onrender.com/api",
    useBackendAuth: true // Connected to live Django JWT backend on Render + Supabase PostgreSQL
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
      users: [],
      clients: [],
      leads: [],
      monthlyRevenue: [],
      transactions: [],
      invoices: [],
      recurringSchedules: [],
      proposals: [],
      tasks: [],
      assets: [],
      auditLogs: [],
      notifications: [],
      reminderSettings: {
        threeDaysBefore: true,
        onDueDate: true,
        sevenDaysOverdue: true
      },
      reminderLog: []
    };
  }

  App.getSeedData = buildSeedData;
})();
