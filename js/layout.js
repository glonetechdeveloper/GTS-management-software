/* Glonetech Solutions: Shared Layout Shell, Theme Toggle, Icons, Role Switcher, Modals & Toasts
 * Uses assets/logow4.png (white transparent mark, auto-inverted to crisp black in light mode).
 * Security Note: Client-side RBAC hiding below is a visual preview only.
 */
(function () {
  window.App = window.App || {};
  App.config = App.config || {};
  App.config.themeKey = "glonetech_theme";

  // Apply persisted theme immediately on load
  var savedTheme = localStorage.getItem(App.config.themeKey) || "light";
  document.documentElement.setAttribute("data-theme", savedTheme);

  var ICONS = {
    "layout-dashboard": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/></svg>',
    "wallet": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/></svg>',
    "file-text": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><line x1="10" y1="9" x2="8" y2="9"/></svg>',
    "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "file-signature": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M20 19.5v.5a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8.5L20 7.5V14"/><polyline points="14 2 14 8 20 8"/><path d="M8 18h1"/><path d="M18.42 15.61a2.1 2.1 0 1 1 2.97 2.97L16.95 23 13 24l1-3.95z"/></svg>',
    "kanban": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18"/><path d="M15 3v18"/></svg>',
    "film": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="20" rx="2.18"/><line x1="7" y1="2" x2="7" y2="22"/><line x1="17" y1="2" x2="17" y2="22"/><line x1="2" y1="12" x2="22" y2="12"/><line x1="2" y1="7" x2="7" y2="7"/><line x1="2" y1="17" x2="7" y2="17"/><line x1="17" y1="17" x2="22" y2="17"/><line x1="17" y1="7" x2="22" y2="7"/></svg>',
    "bar-chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/></svg>',
    "folder": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    "external-link": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>',
    "chevron-left": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 18 9 12 15 6"/></svg>',
    "chevron-right": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>',
    "bell": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>',
    "sun": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>',
    "moon": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>',
    "rotate-ccw": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>',
    "log-out": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>',
    "info": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
    "trending-up": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>',
    "trending-down": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 17 13.5 8.5 8.5 13.5 2 7"/><polyline points="16 17 22 17 22 11"/></svg>',
    "alert-circle": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
    "check-square": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 11 12 14 22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg>',
    "repeat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>',
    "eye": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>',
    "eye-off": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"/><path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/><path d="M6.61 6.61A13.526 13.526 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/><line x1="2" y1="2" x2="22" y2="22"/></svg>',
    "x": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>',
    "plus": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
    "download": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    "printer": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></svg>',
    "trash": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>',
    "edit": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>',
    "copy": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>',
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "calendar": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>'
  };

  var NAV_GROUPS = [
    {
      label: "Workspace",
      items: [
        { id: "dashboard", label: "Dashboard", href: "dashboard.html", icon: "layout-dashboard", perm: null },
        { id: "finance", label: "Finance Tracker", href: "finance.html", icon: "wallet", perm: "can_view_finance" },
        { id: "invoices", label: "Invoices", href: "invoices.html", icon: "file-text", perm: "can_manage_invoices" }
      ]
    },
    {
      label: "Client Operations",
      items: [
        { id: "crm", label: "CRM & Pipeline", href: "crm.html", icon: "users", perm: "can_edit_crm" },
        { id: "proposals", label: "Proposals", href: "proposals.html", icon: "file-signature", perm: "can_edit_crm" },
        { id: "projects", label: "Projects & Tasks", href: "projects.html", icon: "kanban", perm: null },
        { id: "calendar", label: "Contents Calendar", href: "calendar.html", icon: "calendar", perm: null },
        { id: "storyboards", label: "Storyboards", href: "storyboards.html", icon: "film", perm: null },
        { id: "assets", label: "Asset Library", href: "assets.html", icon: "folder", perm: "can_manage_dam" }
      ]
    },
    {
      label: "Agency",
      items: [
        { id: "team", label: "Team & Capacity", href: "team.html", icon: "bar-chart", perm: "can_assign_tasks" },
        { id: "admin", label: "Admin & RBAC", href: "admin.html", icon: "shield", perm: "can_create_users" },
        { id: "portal", label: "Client Portal", href: "portal.html", icon: "external-link", perm: null }
      ]
    }
  ];

  App.utils = {
    escapeHtml: function (str) {
      return String(str == null ? "" : str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    },

    getCurrencyCode: function () {
      var saved = localStorage.getItem(App.config.currencyKey || "glonetech_currency") || "USD";
      return (App.config.currencies && App.config.currencies[saved]) ? saved : "USD";
    },

    getCurrencyInfo: function () {
      var code = App.utils.getCurrencyCode();
      return (App.config.currencies && App.config.currencies[code]) || { code: "USD", symbol: "$", label: "USD ($)", locale: "en-US", rateFromUsd: 1 };
    },

    convertFromUsd: function (amount) {
      var info = App.utils.getCurrencyInfo();
      return Number(amount || 0) * info.rateFromUsd;
    },

    formatCurrency: function (amount) {
      var info = App.utils.getCurrencyInfo();
      var converted = Number(amount || 0) * info.rateFromUsd;
      var abs = Math.abs(converted).toLocaleString(info.locale || "en-US", {
        minimumFractionDigits: 0,
        maximumFractionDigits: converted % 1 === 0 ? 0 : 0
      });
      return (converted < 0 ? "-" : "") + info.symbol + abs;
    },

    formatCurrencyShort: function (amount) {
      var info = App.utils.getCurrencyInfo();
      var converted = Number(amount || 0) * info.rateFromUsd;
      var abs = Math.abs(converted);
      var sign = converted < 0 ? "-" : "";
      if (abs >= 1000000) {
        return sign + info.symbol + (abs / 1000000).toFixed(abs % 1000000 === 0 ? 0 : 1) + "M";
      }
      if (abs >= 1000) {
        return sign + info.symbol + Math.round(abs / 1000) + "k";
      }
      return sign + info.symbol + Math.round(abs);
    },

    formatInputCommas: function (raw) {
      var str = String(raw == null ? "" : raw).replace(/[^0-9.]/g, "");
      if (!str) return "";
      var parts = str.split(".");
      var intPart = parts[0].replace(/^0+(?=\d)/, "");
      var formattedInt = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
      if (parts.length > 1) {
        return formattedInt + "." + parts[1].slice(0, 2);
      }
      return formattedInt;
    },

    parseMoneyToUsd: function (valueStr, currencyCode) {
      var clean = String(valueStr == null ? "" : valueStr).replace(/,/g, "").trim();
      var num = parseFloat(clean);
      if (isNaN(num) || num < 0) return 0;
      var info = (App.config.currencies && App.config.currencies[currencyCode]) || { rateFromUsd: 1 };
      return num / (info.rateFromUsd || 1);
    },

    formatDate: function (isoDate) {
      if (!isoDate || isoDate === "N/A") return "N/A";
      var d = new Date(isoDate + "T00:00:00");
      if (isNaN(d.getTime())) return isoDate;
      return d.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
    },

    getTheme: function () {
      return document.documentElement.getAttribute("data-theme") || "light";
    },

    getCssVar: function (name) {
      return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    },

    isBalancesVisible: function () {
      return sessionStorage.getItem("glonetech_balances_visible") === "true";
    },

    formatBalance: function (amount) {
      if (!App.utils.isBalancesVisible()) return "••••••";
      return App.utils.formatCurrency(amount);
    }
  };

  App.ui = {
    icon: function (name) {
      return ICONS[name] || ICONS["info"];
    },

    toggleTheme: function (onThemeChange) {
      var current = App.utils.getTheme();
      var next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem(App.config.themeKey, next);
      document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
        btn.innerHTML = next === "dark" ? ICONS["sun"] : ICONS["moon"];
        var label = next === "dark" ? "Switch to light mode" : "Switch to dark mode";
        btn.setAttribute("aria-label", label);
        btn.setAttribute("title", label);
      });
      if (typeof onThemeChange === "function") {
        onThemeChange(next);
      }
      window.dispatchEvent(new CustomEvent("glonetech:themechange", { detail: { theme: next } }));
    },

    mountThemeToggle: function (elId, onThemeChange) {
      var btn = document.getElementById(elId);
      if (!btn) return;
      var theme = App.utils.getTheme();
      btn.setAttribute("data-theme-toggle", "true");
      btn.innerHTML = theme === "dark" ? ICONS["sun"] : ICONS["moon"];
      var label = theme === "dark" ? "Switch to light mode" : "Switch to dark mode";
      btn.setAttribute("aria-label", label);
      btn.setAttribute("title", label);
      btn.addEventListener("click", function () {
        App.ui.toggleTheme(onThemeChange);
      });
    },

    updateBalanceToggleBtn: function (btn) {
      if (!btn) return;
      var visible = App.utils.isBalancesVisible();
      btn.innerHTML = (visible ? ICONS["eye-off"] : ICONS["eye"]) + ' <span>' + (visible ? "Hide Balances" : "Show Balances") + "</span>";
      btn.setAttribute("aria-pressed", visible ? "true" : "false");
      btn.setAttribute("title", visible ? "Hide financial balances" : "Reveal financial balances");
    },

    mountBalanceToggle: function (elId, onToggle) {
      var btn = document.getElementById(elId);
      if (!btn) return;
      App.ui.updateBalanceToggleBtn(btn);
      btn.addEventListener("click", function () {
        var next = !App.utils.isBalancesVisible();
        sessionStorage.setItem("glonetech_balances_visible", next ? "true" : "false");
        document.querySelectorAll("[data-balance-toggle]").forEach(function (b) {
          App.ui.updateBalanceToggleBtn(b);
        });
        if (typeof onToggle === "function") onToggle(next);
        window.dispatchEvent(new CustomEvent("glonetech:balancevisibility", { detail: { visible: next } }));
      });
    },

    toast: function (message, variant) {
      var container = document.getElementById("toast-container");
      if (!container) {
        container = document.createElement("div");
        container.id = "toast-container";
        container.className = "toast-container";
        document.body.appendChild(container);
      }
      var el = document.createElement("div");
      el.className = "toast" + (variant ? " toast-" + variant : "");
      el.setAttribute("role", "status");
      el.innerHTML =
        '<div class="toast-body">' + App.utils.escapeHtml(message) + "</div>" +
        '<button type="button" class="toast-close" aria-label="Dismiss notification">' + ICONS["x"] + "</button>";
      el.querySelector(".toast-close").addEventListener("click", function () {
        el.remove();
      });
      container.appendChild(el);
      setTimeout(function () {
        if (el.parentNode) el.remove();
      }, 4200);
    },

    confirm: function (options) {
      var opts = options || {};
      return new Promise(function (resolve) {
        var backdrop = document.createElement("div");
        backdrop.className = "modal-backdrop";
        backdrop.innerHTML =
          '<div class="modal-dialog" role="dialog" aria-modal="true">' +
            '<div class="modal-header">' +
              '<h2 class="modal-title">' + App.utils.escapeHtml(opts.title || "Confirm Action") + "</h2>" +
              '<button type="button" class="icon-btn" data-close="true" aria-label="Close modal">' + ICONS["x"] + "</button>" +
            "</div>" +
            '<div class="modal-body">' +
              '<p style="margin:0;color:var(--color-text-secondary);">' + App.utils.escapeHtml(opts.message || "Are you sure you want to continue?") + "</p>" +
            "</div>" +
            '<div class="modal-footer">' +
              '<button type="button" class="btn btn-secondary" data-close="true">' + App.utils.escapeHtml(opts.cancelLabel || "Cancel") + "</button>" +
              '<button type="button" class="btn ' + (opts.danger ? "btn-danger" : "btn-primary") + '" data-confirm="true">' + App.utils.escapeHtml(opts.confirmLabel || "Confirm") + "</button>" +
            "</div>" +
          "</div>";

        function cleanup(result) {
          backdrop.remove();
          resolve(result);
        }

        backdrop.addEventListener("click", function (e) {
          if (e.target === backdrop || e.target.closest("[data-close]")) {
            cleanup(false);
          } else if (e.target.closest("[data-confirm]")) {
            cleanup(true);
          }
        });
        document.body.appendChild(backdrop);
      });
    },

    setCurrency: function (code, onCurrencyChange) {
      if (!App.config.currencies || !App.config.currencies[code]) return;
      localStorage.setItem(App.config.currencyKey, code);
      var info = App.config.currencies[code];
      App.config.currencySymbol = info.symbol;
      App.config.currencyLocale = info.locale;
      document.querySelectorAll("[data-currency-select]").forEach(function (sel) {
        sel.value = code;
      });
      if (typeof onCurrencyChange === "function") {
        onCurrencyChange(code);
      }
      window.dispatchEvent(new CustomEvent("glonetech:currencychange", { detail: { currency: code } }));
      App.ui.toast("Currency switched to " + info.label + ". Values converted automatically.", "info");
    },

    currencyOptionsHtml: function (selectedCode) {
      var active = selectedCode || App.utils.getCurrencyCode();
      return Object.keys(App.config.currencies || { USD: {} }).map(function (code) {
        var c = App.config.currencies[code];
        return '<option value="' + code + '"' + (code === active ? " selected" : "") + ">" + c.code + " (" + c.symbol + ")</option>";
      }).join("");
    },

    bindMoneyInput: function (inputEl) {
      if (!inputEl) return;
      inputEl.value = App.utils.formatInputCommas(inputEl.value);
      inputEl.addEventListener("input", function () {
        var caretFromEnd = inputEl.value.length - (inputEl.selectionStart || 0);
        inputEl.value = App.utils.formatInputCommas(inputEl.value);
        var nextPos = Math.max(0, inputEl.value.length - caretFromEnd);
        try { inputEl.setSelectionRange(nextPos, nextPos); } catch (e) {}
      });
    },

    mountCurrencySelect: function (elId, onCurrencyChange) {
      var sel = document.getElementById(elId);
      if (!sel) return;
      var active = App.utils.getCurrencyCode();
      var list = Object.keys(App.config.currencies || { USD: {} });
      sel.setAttribute("data-currency-select", "true");
      sel.innerHTML = list.map(function (code) {
        var c = App.config.currencies[code];
        return '<option value="' + code + '"' + (code === active ? " selected" : "") + ">" + c.code + " (" + c.symbol + ")</option>";
      }).join("");
      sel.addEventListener("change", function () {
        App.ui.setCurrency(sel.value, onCurrencyChange);
      });
    },

    logoMarkup: function (mode) {
      if (mode === "auth") {
        return '<img src="assets/logow4.png" alt="Glonetech Solutions" class="auth-logo-img brand-logo-img">';
      }
      if (mode === "portal") {
        return '<img src="assets/logow4.png" alt="Glonetech Solutions" class="portal-logo-img brand-logo-img">';
      }
      return (
        '<img src="assets/logow4.png" alt="Glonetech Solutions" class="sidebar-logo-img brand-logo-img">' +
        '<img src="assets/logow2.png" alt="Glonetech" class="sidebar-logo-icon-img brand-logo-img">'
      );
    },

    isAuthenticated: function () {
      var token = localStorage.getItem(App.config.accessTokenKey || "glonetech_access_token");
      var session = localStorage.getItem(App.config.sessionKey || "glonetech_session_user");
      return Boolean(token && session);
    },

    requireAuth: function () {
      var page = (window.location.pathname.split("/").pop() || "").toLowerCase();
      var isPublic = (page === "index.html" || page === "");
      if (isPublic) return true;
      if (!App.ui.isAuthenticated()) {
        document.documentElement.style.visibility = "hidden";
        window.location.replace("index.html");
        return false;
      }
      return true;
    },

    forceSignOut: function (e) {
      if (e && e.preventDefault) e.preventDefault();
      if (App.ui._idleTimer) {
        clearInterval(App.ui._idleTimer);
        App.ui._idleTimer = null;
      }
      localStorage.removeItem("glonetech_last_activity");
      sessionStorage.removeItem("glonetech_balances_visible");
      if (App.api && typeof App.api.logout === "function") {
        App.api.logout();
      } else {
        localStorage.removeItem(App.config.accessTokenKey || "glonetech_access_token");
        localStorage.removeItem(App.config.refreshTokenKey || "glonetech_refresh_token");
        localStorage.removeItem(App.config.sessionKey || "glonetech_session_user");
        localStorage.removeItem(App.config.activeRoleKey || "glonetech_active_role");
      }
      window.location.replace("index.html");
    },

    startIdleMonitor: function () {
      var page = (window.location.pathname.split("/").pop() || "").toLowerCase();
      if (page === "index.html" || page === "") return;
      if (!App.ui.isAuthenticated()) return;
      if (App.ui._idleTimerStarted) return;
      App.ui._idleTimerStarted = true;

      var IDLE_LIMIT_MS = 5 * 60 * 1000;   // 5 minutes total inactivity
      var WARN_BEFORE_MS = 60 * 1000;      // Warn 60 seconds before logout (at 4:00)
      var ACTIVITY_KEY = "glonetech_last_activity";
      var warningOpen = false;
      var modalEl = null;

      function getLastActivity() {
        var stored = parseInt(localStorage.getItem(ACTIVITY_KEY) || "0", 10);
        return stored > 0 ? stored : Date.now();
      }

      function touchActivity() {
        localStorage.setItem(ACTIVITY_KEY, String(Date.now()));
      }

      function closeWarning() {
        warningOpen = false;
        if (modalEl && modalEl.parentNode) {
          modalEl.parentNode.removeChild(modalEl);
        }
        modalEl = null;
      }

      function showWarning(secondsLeft) {
        if (!modalEl) {
          warningOpen = true;
          modalEl = document.createElement("div");
          modalEl.id = "idle-warning-modal";
          modalEl.className = "modal-backdrop";
          modalEl.style.zIndex = "9999";
          modalEl.innerHTML =
            '<div class="modal-dialog" role="alertdialog" aria-modal="true" aria-labelledby="idle-warn-title" style="max-width:420px;">' +
              '<div class="modal-header">' +
                '<h2 class="modal-title" id="idle-warn-title">Session Expiring Soon</h2>' +
              "</div>" +
              '<div class="modal-body">' +
                '<p style="margin:0;color:var(--color-text-secondary);line-height:1.5;">' +
                  'You have been inactive for a while. For your security, you will be automatically signed out in ' +
                  '<strong id="idle-countdown-sec" class="tabular-nums" style="color:var(--color-text-primary);">' + secondsLeft + '</strong> seconds.' +
                "</p>" +
              "</div>" +
              '<div class="modal-footer">' +
                '<button type="button" class="btn btn-secondary" id="idle-signout-now-btn">Sign Out Now</button>' +
                '<button type="button" class="btn btn-primary" id="idle-stay-btn">Stay Signed In</button>' +
              "</div>" +
            "</div>";
          document.body.appendChild(modalEl);

          document.getElementById("idle-stay-btn").addEventListener("click", function () {
            touchActivity();
            closeWarning();
          });
          document.getElementById("idle-signout-now-btn").addEventListener("click", function () {
            App.ui.forceSignOut();
          });
        }
        var secEl = document.getElementById("idle-countdown-sec");
        if (secEl) secEl.textContent = String(Math.max(0, secondsLeft));
      }

      touchActivity();

      var lastTouchThrottle = 0;
      function onUserActivity() {
        if (warningOpen) return; // Require explicit click on "Stay Signed In" once warning is shown
        var now = Date.now();
        if (now - lastTouchThrottle < 1000) return;
        lastTouchThrottle = now;
        touchActivity();
      }

      ["mousemove", "mousedown", "keydown", "scroll", "touchstart", "click"].forEach(function (evt) {
        window.addEventListener(evt, onUserActivity, { passive: true });
      });

      App.ui._idleTimer = setInterval(function () {
        if (!App.ui.isAuthenticated()) {
          clearInterval(App.ui._idleTimer);
          App.ui._idleTimer = null;
          return;
        }
        var elapsed = Date.now() - getLastActivity();
        var remainingMs = IDLE_LIMIT_MS - elapsed;

        if (remainingMs <= 0) {
          closeWarning();
          App.ui.forceSignOut();
          return;
        }

        if (remainingMs <= WARN_BEFORE_MS) {
          var secs = Math.ceil(remainingMs / 1000);
          showWarning(secs);
        } else if (warningOpen) {
          // Another tab refreshed activity
          closeWarning();
        }
      }, 1000);
    },

    renderShell: function (options) {
      if (!App.ui.requireAuth()) return;
      var activePage = options.activePage || "dashboard";
      var breadcrumbTitle = options.title || "Dashboard";
      var activeRole = App.api.getActiveRoleName();
      var perms = App.api.getPermissionsForRole(activeRole);
      var sessionUser = App.api.getSessionUser();
      var db = App.api.getDbSync();
      var unreadCount = db.notifications.filter(function (n) { return !n.read; }).length;
      var theme = App.utils.getTheme();

      var collapsed = localStorage.getItem(App.config.sidebarKey) === "true";
      document.body.classList.toggle("sidebar-collapsed", collapsed);

      var navHtml = NAV_GROUPS.map(function (group) {
        var itemsHtml = group.items.map(function (item) {
          var allowed = !item.perm || perms[item.perm];
          if (activeRole === "Client" && item.id !== "portal") {
            allowed = false;
          }
          if (!allowed) return "";
          var isActive = item.id === activePage;
          return (
            '<a href="' + item.href + '" class="sidebar-nav-item' + (isActive ? " active" : "") + '" title="' + App.utils.escapeHtml(item.label) + '">' +
              ICONS[item.icon] +
              '<span class="sidebar-nav-label">' + App.utils.escapeHtml(item.label) + "</span>" +
            "</a>"
          );
        }).join("");
        if (!itemsHtml) return "";
        return '<div class="sidebar-section-label">' + App.utils.escapeHtml(group.label) + "</div>" + itemsHtml;
      }).join("");

      var roles = ["Super Admin", "Manager", "Team Member", "New Intake", "Client"];
      var roleOptionsHtml = roles.map(function (r) {
        return '<option value="' + r + '"' + (r === activeRole ? " selected" : "") + ">" + r + "</option>";
      }).join("");

      var notifItemsHtml = db.notifications.map(function (n) {
        return (
          '<div class="list-item">' +
            '<div class="list-item-main">' +
              '<div class="list-item-title">' + App.utils.escapeHtml(n.title) + "</div>" +
              '<div class="list-item-meta">' + App.utils.escapeHtml(n.time) + "</div>" +
            "</div>" +
            (n.read ? "" : '<span class="badge badge-brand">New</span>') +
          "</div>"
        );
      }).join("");

      var sidebarMount = document.getElementById("sidebar-mount");
      if (sidebarMount) {
        sidebarMount.className = "sidebar";
        sidebarMount.setAttribute("aria-label", "Primary navigation");
        sidebarMount.innerHTML =
          '<div class="sidebar-header">' +
            '<a href="dashboard.html" class="sidebar-brand-link" title="Glonetech Solutions">' +
              App.ui.logoMarkup("sidebar") +
            "</a>" +
            '<button type="button" id="sidebar-collapse-toggle" class="sidebar-collapse-btn" title="' + (collapsed ? "Expand sidebar" : "Collapse sidebar") + '" aria-label="' + (collapsed ? "Expand sidebar" : "Collapse sidebar") + '">' +
              (collapsed ? ICONS["chevron-right"] : ICONS["chevron-left"]) +
            "</button>" +
          "</div>" +
          '<nav class="sidebar-nav">' + navHtml + "</nav>" +
          '<div class="sidebar-footer">' +
            '<div class="sidebar-user-card">' +
              '<div class="avatar avatar-sm">' + App.utils.escapeHtml(sessionUser.initials || "DO") + "</div>" +
              '<div class="sidebar-user-info">' +
                '<div class="sidebar-user-name">' + App.utils.escapeHtml(sessionUser.name) + "</div>" +
                '<div class="sidebar-user-role">' + App.utils.escapeHtml(activeRole) + "</div>" +
              "</div>" +
            "</div>" +
            '<a href="index.html" id="sign-out-link" class="btn btn-ghost btn-sm sidebar-reset-btn" title="Sign Out">' +
              ICONS["log-out"] +
              '<span class="sidebar-reset-label">Sign Out</span>' +
            "</a>" +
          "</div>";
      }

      var topbarMount = document.getElementById("topbar-mount");
      if (topbarMount) {
        var activeCur = App.utils.getCurrencyCode();
        var curOptionsHtml = Object.keys(App.config.currencies).map(function (code) {
          var c = App.config.currencies[code];
          return '<option value="' + code + '"' + (code === activeCur ? " selected" : "") + ">" + c.code + " (" + c.symbol + ")</option>";
        }).join("");
        topbarMount.className = "topbar";
        topbarMount.innerHTML =
          '<div class="topbar-left">' +
            '<button type="button" id="mobile-menu-toggle" class="mobile-menu-btn" aria-label="Open navigation menu">' +
              ICONS["menu"] +
            "</button>" +
            '<nav class="breadcrumbs" aria-label="Breadcrumb">' +
              (options.breadcrumbParent
                ? '<a href="' + App.utils.escapeHtml(options.breadcrumbParent.href) + '">' + App.utils.escapeHtml(options.breadcrumbParent.label) + '</a><span class="breadcrumb-sep">/</span>'
                : "") +
              '<span class="breadcrumb-current">' + App.utils.escapeHtml(breadcrumbTitle) + "</span>" +
            "</nav>" +
          "</div>" +
          '<div class="topbar-right">' +
            '<div class="role-switcher-wrap" title="Switch display currency with automatic conversion">' +
              '<select id="topbar-currency-select" data-currency-select="true" class="role-switcher-select" aria-label="Currency">' +
                curOptionsHtml +
              "</select>" +
            "</div>" +
            '<button type="button" id="topbar-theme-toggle" class="icon-btn icon-btn-bordered" data-theme-toggle="true" aria-label="' + (theme === "dark" ? "Switch to light mode" : "Switch to dark mode") + '" title="' + (theme === "dark" ? "Switch to light mode" : "Switch to dark mode") + '">' +
              (theme === "dark" ? ICONS["sun"] : ICONS["moon"]) +
            "</button>" +
            '<div class="popover-wrap">' +
              '<button type="button" id="notif-toggle-btn" class="icon-btn icon-btn-bordered" aria-label="Open notifications">' +
                ICONS["bell"] +
                (unreadCount > 0 ? '<span class="notif-count-badge">' + unreadCount + "</span>" : "") +
              "</button>" +
              '<div id="notif-popover" class="popover-panel" role="region" aria-label="Notifications">' +
                '<div class="popover-header">' +
                  "<span>Notifications</span>" +
                  '<button type="button" id="mark-notif-read-btn" class="btn btn-ghost btn-sm">Mark all read</button>' +
                "</div>" +
                '<div class="list-group">' + notifItemsHtml + "</div>" +
              "</div>" +
            "</div>" +
          "</div>";
      }

      var backdrop = document.getElementById("sidebar-backdrop");
      if (!backdrop) {
        backdrop = document.createElement("div");
        backdrop.id = "sidebar-backdrop";
        backdrop.className = "sidebar-backdrop";
        document.body.appendChild(backdrop);
      }

      App.ui.bindShellEvents(options);

      // Fetch live notifications from Django backend
      if (App.config.useBackendAuth && typeof App.api.getNotifications === "function") {
        App.api.getNotifications().then(function (list) {
          var popList = document.querySelector("#notif-popover .list-group");
          var bellBtn = document.getElementById("notif-toggle-btn");
          if (!popList || !bellBtn) return;
          var unread = (list || []).filter(function (n) { return !n.read; }).length;
          var existingBadge = bellBtn.querySelector(".notif-count-badge");
          if (unread > 0) {
            if (existingBadge) {
              existingBadge.textContent = unread;
            } else {
              var span = document.createElement("span");
              span.className = "notif-count-badge";
              span.textContent = unread;
              bellBtn.appendChild(span);
            }
          } else if (existingBadge) {
            existingBadge.remove();
          }
          popList.innerHTML = (list && list.length)
            ? list.map(function (n) {
                var inner =
                  '<div class="list-item-main">' +
                    '<div class="list-item-title">' + App.utils.escapeHtml(n.title) + "</div>" +
                    (n.message ? '<div class="list-item-meta" style="margin-top:2px;">' + App.utils.escapeHtml(n.message) + "</div>" : "") +
                    '<div class="list-item-meta">' + App.utils.escapeHtml(n.time || "") + "</div>" +
                  "</div>" +
                  (n.read ? "" : '<span class="badge badge-brand">New</span>');
                return '<div class="list-item" style="cursor:' + (n.link ? "pointer" : "default") + ';" data-notif-id="' + App.utils.escapeHtml(n.id || "") + '" data-notif-link="' + App.utils.escapeHtml(n.link || "") + '">' + inner + "</div>";
              }).join("")
            : '<div class="list-item"><div class="list-item-meta">No notifications yet.</div></div>';

          popList.querySelectorAll("[data-notif-id]").forEach(function (el) {
            el.addEventListener("click", function () {
              var nid = el.getAttribute("data-notif-id");
              var link = el.getAttribute("data-notif-link");
              if (nid && typeof App.api.markNotificationRead === "function") {
                App.api.markNotificationRead(nid).then(function () {
                  if (link) window.location.href = link;
                });
              } else if (link) {
                window.location.href = link;
              }
            });
          });
        });
      }
    },

    bindShellEvents: function (options) {
      var collapseBtn = document.getElementById("sidebar-collapse-toggle");
      if (collapseBtn) {
        collapseBtn.addEventListener("click", function () {
          var isCollapsed = document.body.classList.toggle("sidebar-collapsed");
          localStorage.setItem(App.config.sidebarKey, String(isCollapsed));
          collapseBtn.innerHTML = isCollapsed ? ICONS["chevron-right"] : ICONS["chevron-left"];
          collapseBtn.title = isCollapsed ? "Expand sidebar" : "Collapse sidebar";
          collapseBtn.setAttribute("aria-label", collapseBtn.title);
          if (typeof options.onResize === "function") {
            setTimeout(options.onResize, 160);
          }
        });
      }

      var mobileBtn = document.getElementById("mobile-menu-toggle");
      var backdrop = document.getElementById("sidebar-backdrop");
      if (mobileBtn) {
        mobileBtn.addEventListener("click", function () {
          document.body.classList.toggle("mobile-nav-open");
        });
      }
      if (backdrop) {
        backdrop.addEventListener("click", function () {
          document.body.classList.remove("mobile-nav-open");
        });
      }

      var themeBtn = document.getElementById("topbar-theme-toggle");
      if (themeBtn) {
        themeBtn.addEventListener("click", function () {
          App.ui.toggleTheme(options.onThemeChange);
        });
      }

      var curSelect = document.getElementById("topbar-currency-select");
      if (curSelect) {
        curSelect.addEventListener("change", function () {
          App.ui.setCurrency(curSelect.value, function () {
            if (typeof options.onCurrencyChange === "function") {
              options.onCurrencyChange(curSelect.value);
            } else if (typeof options.onRoleChange === "function") {
              options.onRoleChange(App.api.getActiveRoleName());
            }
          });
        });
      }

      var roleSelect = document.getElementById("preview-role-select");
      if (roleSelect) {
        roleSelect.addEventListener("change", function () {
          var nextRole = roleSelect.value;
          App.api.setActiveRole(nextRole).then(function () {
            App.ui.toast("Switched UI preview role to " + nextRole + ".", "success");
            App.ui.renderShell(options);
            if (typeof options.onRoleChange === "function") {
              options.onRoleChange(nextRole);
            }
          });
        });
      }

      var notifBtn = document.getElementById("notif-toggle-btn");
      var notifPopover = document.getElementById("notif-popover");
      if (notifBtn && notifPopover) {
        notifBtn.addEventListener("click", function (e) {
          e.stopPropagation();
          notifPopover.classList.toggle("open");
        });
        document.addEventListener("click", function (e) {
          if (!notifPopover.contains(e.target) && e.target !== notifBtn) {
            notifPopover.classList.remove("open");
          }
        });
      }

      var markReadBtn = document.getElementById("mark-notif-read-btn");
      if (markReadBtn) {
        markReadBtn.addEventListener("click", function () {
          App.api.markNotificationsRead().then(function () {
            App.ui.toast("All notifications marked as read.", "success");
            App.ui.renderShell(options);
          });
        });
      }

      var signOutLink = document.getElementById("sign-out-link");
      if (signOutLink) {
        signOutLink.addEventListener("click", App.ui.forceSignOut);
      }
    }
  };

  // Block browser Back / Forward cache (bfcache) from restoring protected pages after logout
  window.addEventListener("pageshow", function () {
    App.ui.requireAuth();
  });

  // Automatically start 5-minute inactivity monitor on all authenticated pages (including Client Portal)
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      App.ui.startIdleMonitor();
    });
  } else {
    App.ui.startIdleMonitor();
  }
})();
