/* Glonetech Solutions: Async Mock API Layer (localStorage)
 * All reads and writes go through App.api returning Promises so swapping
 * to a real Python/Django REST backend later requires zero HTML changes.
 * Note: Client-side login checks and RBAC flags are frontend simulations only.
 */
(function () {
  window.App = window.App || {};

  function clone(obj) {
    return JSON.parse(JSON.stringify(obj));
  }

  function loadDb() {
    var key = App.config.storageKey;
    try {
      var raw = localStorage.getItem(key);
      if (raw) {
        return JSON.parse(raw);
      }
    } catch (e) {
      // Fallback to seed if storage is malformed
    }
    var seed = App.getSeedData();
    saveDb(seed);
    return seed;
  }

  function saveDb(db) {
    localStorage.setItem(App.config.storageKey, JSON.stringify(db));
  }

  function resolve(value) {
    return Promise.resolve(clone(value));
  }

  function makeId(prefix) {
    return prefix + "-" + Math.floor(100 + Math.random() * 899) + Date.now().toString().slice(-3);
  }

  function nowTimestamp() {
    var d = new Date();
    var pad = function (n) { return String(n).padStart(2, "0"); };
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()) + " " + pad(d.getHours()) + ":" + pad(d.getMinutes());
  }

  function addAuditEntry(db, action, moduleName, detail) {
    var user = App.api.getActiveRoleName();
    db.auditLogs.unshift({
      id: makeId("AUD"),
      timestamp: nowTimestamp(),
      user: user + " (Preview)",
      action: action,
      module: moduleName,
      detail: detail
    });
  }

  function authFetch(path, options) {
    var opts = Object.assign({}, options || {});
    var token = localStorage.getItem(App.config.accessTokenKey) || "";
    opts.headers = Object.assign(
      { "Content-Type": "application/json" },
      opts.headers || {},
      token ? { "Authorization": "Bearer " + token } : {}
    );
    return fetch(App.config.apiBaseUrl + path, opts).then(function (res) {
      return res.text().then(function (text) {
        var data = {};
        if (text) {
          try {
            data = JSON.parse(text);
          } catch (e) {
            data = {
              ok: false,
              error: res.status === 404
                ? "Endpoint not found (" + res.status + "). Please refresh and try again."
                : "Server returned an unexpected response (HTTP " + res.status + ")."
            };
          }
        }
        return { ok: res.ok, status: res.status, data: data };
      });
    });
  }

  App.api = {
    getDbSync: function () {
      return loadDb();
    },

    resetDemoData: function () {
      var seed = App.getSeedData();
      saveDb(seed);
      localStorage.setItem(App.config.activeRoleKey, "Super Admin");
      return resolve({ ok: true });
    },

    /* Session & UI Preview Role (supports live Django JWT when App.config.useBackendAuth is true) */
    login: function (email, password) {
      if (App.config.useBackendAuth) {
        return fetch(App.config.apiBaseUrl + "/auth/login/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email: email, password: password })
        })
          .then(function (res) { return res.json().then(function (data) { return { status: res.status, data: data }; }); })
          .then(function (out) {
            if (!out.data || !out.data.ok) {
              return { ok: false, error: (out.data && out.data.error) || "Invalid email address or password." };
            }
            var user = out.data.user;
            localStorage.setItem(App.config.accessTokenKey, out.data.access);
            localStorage.setItem(App.config.refreshTokenKey, out.data.refresh);
            localStorage.setItem(App.config.sessionKey, JSON.stringify(user));
            localStorage.setItem(App.config.activeRoleKey, user.role);
            sessionStorage.removeItem("glonetech_balances_visible");
            return { ok: true, user: user };
          })
          .catch(function () {
            return { ok: false, error: "Could not reach authentication server. Confirm the Django API is running." };
          });
      }

      var db = loadDb();
      var normalized = String(email || "").trim().toLowerCase();
      var user = db.users.find(function (u) {
        return u.email.toLowerCase() === normalized && u.password === password;
      });
      if (!user) {
        return resolve({ ok: false, error: "Invalid email address or password. Please check your credentials and try again." });
      }
      localStorage.setItem(App.config.sessionKey, JSON.stringify({
        id: user.id,
        name: user.name,
        email: user.email,
        role: user.role,
        initials: user.initials,
        clientId: user.clientId || ""
      }));
      localStorage.setItem(App.config.activeRoleKey, user.role);
      addAuditEntry(db, "User Login", "Auth", user.email + " signed in.");
      saveDb(db);
      return resolve({ ok: true, user: user });
    },

    resetPassword: function (currentPassword, newPassword, confirmPassword) {
      if (App.config.useBackendAuth) {
        return authFetch("/auth/reset-password/", {
          method: "POST",
          body: JSON.stringify({
            currentPassword: currentPassword,
            newPassword: newPassword,
            confirmPassword: confirmPassword
          })
        })
          .then(function (out) {
            if (!out.ok || !out.data.ok) {
              var msg = (out.data && (out.data.error || out.data.detail)) || "Could not update password.";
              if (out.data && out.data.errors && typeof out.data.errors === "object") {
                var k = Object.keys(out.data.errors)[0];
                if (k && out.data.errors[k]) {
                  msg = Array.isArray(out.data.errors[k]) ? out.data.errors[k][0] : String(out.data.errors[k]);
                }
              }
              return { ok: false, error: msg };
            }
            localStorage.setItem(App.config.sessionKey, JSON.stringify(out.data.user));
            return { ok: true, user: out.data.user };
          })
          .catch(function () {
            return { ok: false, error: "Could not reach authentication server." };
          });
      }
      var db = loadDb();
      var session = App.api.getSessionUser();
      var user = db.users.find(function (u) { return u.email === session.email; });
      if (user) {
        user.password = newPassword;
        user.forceReset = false;
        saveDb(db);
      }
      return resolve({ ok: true, user: user });
    },

    getSessionUser: function () {
      try {
        var raw = localStorage.getItem(App.config.sessionKey);
        if (raw) return JSON.parse(raw);
      } catch (e) {}
      return {
        id: "",
        name: "User",
        email: "",
        role: "",
        initials: "GT",
        clientId: ""
      };
    },

    logout: function () {
      if (App.config.useBackendAuth) {
        var access = localStorage.getItem(App.config.accessTokenKey) || "";
        var refresh = localStorage.getItem(App.config.refreshTokenKey) || "";
        if (access) {
          fetch(App.config.apiBaseUrl + "/auth/logout/", {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "Authorization": "Bearer " + access
            },
            body: JSON.stringify({ refresh: refresh })
          }).catch(function () {});
        }
      }
      localStorage.removeItem(App.config.accessTokenKey);
      localStorage.removeItem(App.config.refreshTokenKey);
      localStorage.removeItem(App.config.sessionKey);
      localStorage.removeItem(App.config.activeRoleKey);
      return resolve({ ok: true });
    },

    getActiveRoleName: function () {
      var session = App.api.getSessionUser();
      if (session && session.role) return session.role;
      return localStorage.getItem(App.config.activeRoleKey) || "Super Admin";
    },

    setActiveRole: function (roleName) {
      localStorage.setItem(App.config.activeRoleKey, roleName);
      return resolve({ role: roleName });
    },

    getPermissionsForRole: function (roleName) {
      var db = loadDb();
      var role = roleName || App.api.getActiveRoleName();
      return clone(db.rolePermissions[role] || db.rolePermissions["Team Member"]);
    },

    updateRolePermission: function (roleName, permKey, value) {
      if (App.config.useBackendAuth) {
        return authFetch("/auth/permissions/", {
          method: "PATCH",
          body: JSON.stringify({ role: roleName, permission: permKey, value: Boolean(value) })
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && out.data.error) || "Failed to update permission.");
          }
          var db = loadDb();
          db.rolePermissions[roleName] = db.rolePermissions[roleName] || {};
          db.rolePermissions[roleName][permKey] = Boolean(value);
          saveDb(db);
          return db.rolePermissions;
        });
      }
      var db = loadDb();
      if (!db.rolePermissions[roleName]) {
        db.rolePermissions[roleName] = {};
      }
      db.rolePermissions[roleName][permKey] = Boolean(value);
      addAuditEntry(db, "Permission Updated", "Admin", roleName + ": " + permKey + " set to " + (value ? "Enabled" : "Disabled"));
      saveDb(db);
      return resolve(db.rolePermissions);
    },

    /* Admin: Accounts, RBAC Matrix, Audit Logs */
    getAdminUsers: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/auth/users/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Failed to load accounts.");
          }
          return out.data.users;
        });
      }
      return resolve(loadDb().users);
    },

    provisionUser: function (payload) {
      if (App.config.useBackendAuth) {
        return authFetch("/auth/users/", {
          method: "POST",
          body: JSON.stringify(payload)
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            var errs = out.data && out.data.errors;
            var msg = "Could not create account.";
            if (errs && typeof errs === "object") {
              var firstKey = Object.keys(errs)[0];
              if (firstKey && errs[firstKey].length) msg = firstKey + ": " + errs[firstKey][0];
            }
            return { ok: false, error: msg };
          }
          return { ok: true, user: out.data.user };
        });
      }
      var db = loadDb();
      var initials = payload.name.split(" ").map(function (p) { return p[0]; }).join("").slice(0, 2).toUpperCase();
      var u = {
        id: "USR-" + Math.floor(200 + Math.random() * 799),
        name: payload.name,
        email: payload.email,
        password: payload.password,
        role: payload.role,
        title: payload.title || "Team Member",
        status: payload.forceReset ? "Pending Reset" : "Active",
        forceReset: Boolean(payload.forceReset),
        weeklyCapacity: 40,
        onTimeRate: 95,
        avgRevisions: 1.0,
        initials: initials
      };
      db.users.push(u);
      addAuditEntry(db, "Account Provisioned", "Admin", "Created " + u.email + " (" + u.role + ").");
      saveDb(db);
      return resolve({ ok: true, user: u });
    },

    deleteUser: function (userId) {
      if (App.config.useBackendAuth) {
        return authFetch("/auth/users/" + encodeURIComponent(userId) + "/", {
          method: "DELETE"
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            return { ok: false, error: (out.data && (out.data.error || out.data.detail)) || "Failed to delete account." };
          }
          return { ok: true };
        });
      }
      var db = loadDb();
      db.users = db.users.filter(function (u) { return String(u.id) !== String(userId); });
      addAuditEntry(db, "Account Deleted", "Admin", "Deleted user " + userId);
      saveDb(db);
      return resolve({ ok: true });
    },

    resetUserAccount: function (userId) {
      if (App.config.useBackendAuth) {
        return authFetch("/auth/users/" + encodeURIComponent(userId) + "/reset/", {
          method: "POST",
          body: JSON.stringify({})
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            return { ok: false, error: (out.data && (out.data.error || out.data.detail)) || "Failed to reset account." };
          }
          return { ok: true, user: out.data.user, temporaryPassword: out.data.temporaryPassword };
        });
      }
      var db = loadDb();
      var target = db.users.find(function (u) { return String(u.id) === String(userId); });
      var temp = "Gts" + Math.floor(1000 + Math.random() * 8999) + "!";
      if (target) {
        target.password = temp;
        target.forceReset = true;
        target.status = "Pending Reset";
        addAuditEntry(db, "Account Reset", "Admin", "Reset password for " + target.email);
        saveDb(db);
      }
      return resolve({ ok: true, user: target, temporaryPassword: temp });
    },

    changeUserRole: function (userId, role, mode) {
      if (App.config.useBackendAuth) {
        return authFetch("/auth/users/" + encodeURIComponent(userId) + "/role/", {
          method: "PATCH",
          body: JSON.stringify({ role: role, mode: mode })
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            return { ok: false, error: (out.data && (out.data.error || out.data.detail)) || "Failed to update role." };
          }
          return { ok: true, user: out.data.user };
        });
      }
      return resolve({ ok: true });
    },

    getRolePermissionsMatrix: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/auth/permissions/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Failed to load permissions.");
          }
          var map = {};
          out.data.permissions.forEach(function (row) {
            map[row.role] = row;
          });
          var db = loadDb();
          db.rolePermissions = Object.assign({}, db.rolePermissions, map);
          saveDb(db);
          return map;
        });
      }
      return resolve(loadDb().rolePermissions);
    },

    /* Dashboard & Shared Reads */
    getDashboardData: function () {
      return resolve(loadDb());
    },

    getNotifications: function () {
      if (App.config.useBackendAuth && localStorage.getItem(App.config.accessTokenKey)) {
        return authFetch("/auth/notifications/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) return [];
          var db = loadDb();
          db.notifications = out.data.notifications || [];
          saveDb(db);
          return db.notifications;
        }).catch(function () {
          return loadDb().notifications || [];
        });
      }
      return resolve(loadDb().notifications);
    },

    markNotificationsRead: function () {
      if (App.config.useBackendAuth && localStorage.getItem(App.config.accessTokenKey)) {
        return authFetch("/auth/notifications/mark-read/", { method: "POST" }).then(function () {
          var db = loadDb();
          (db.notifications || []).forEach(function (n) { n.read = true; });
          saveDb(db);
          return db.notifications;
        });
      }
      var db = loadDb();
      db.notifications.forEach(function (n) { n.read = true; });
      saveDb(db);
      return resolve(db.notifications);
    },

    markNotificationRead: function (id) {
      if (App.config.useBackendAuth && localStorage.getItem(App.config.accessTokenKey)) {
        return authFetch("/auth/notifications/" + encodeURIComponent(id) + "/read/", { method: "PATCH" });
      }
      return resolve({ ok: true });
    },

    /* Client Portal (live Django PostgreSQL API) */
    getPortalData: function (clientId) {
      var q = clientId ? ("?clientId=" + encodeURIComponent(clientId)) : "";
      if (App.config.useBackendAuth) {
        return authFetch("/portal/" + q, { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not load portal data.");
          }
          return out.data;
        });
      }
      return resolve({ client: null, deliverables: [], assets: [], invoices: [], availableClients: [] });
    },

    respondPortalDeliverable: function (taskCode, action, comment) {
      if (App.config.useBackendAuth) {
        return authFetch("/portal/deliverables/" + encodeURIComponent(taskCode) + "/respond/", {
          method: "POST",
          body: JSON.stringify({ action: action, comment: comment || "" })
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not submit response.");
          }
          return out.data.task;
        });
      }
      return resolve({ ok: true });
    },

    /* Finance (uses live Django PostgreSQL API when useBackendAuth is true) */
    getFinanceData: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/finance/transactions/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Access denied to Finance Tracker.");
          }
          var db = loadDb();
          db.transactions = out.data.transactions;
          db.monthlyRevenue = out.data.monthlyRevenue;
          saveDb(db);
          return out.data;
        });
      }
      var local = loadDb();
      return resolve({ transactions: local.transactions, monthlyRevenue: local.monthlyRevenue });
    },

    getTransactions: function () {
      return App.api.getFinanceData().then(function (d) { return d.transactions; });
    },

    createTransaction: function (payload) {
      if (App.config.useBackendAuth) {
        return authFetch("/finance/transactions/", {
          method: "POST",
          body: JSON.stringify(payload)
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Could not create transaction.");
          }
          return out.data.transaction;
        });
      }
      var db = loadDb();
      var item = Object.assign({ id: makeId("TXN") }, payload);
      db.transactions.unshift(item);
      addAuditEntry(db, "Transaction Added", "Finance", "Logged " + item.id + " (" + item.type + ": " + item.description + ")");
      saveDb(db);
      return resolve(item);
    },

    updateTransaction: function (id, updates) {
      if (App.config.useBackendAuth) {
        return authFetch("/finance/transactions/" + encodeURIComponent(id) + "/", {
          method: "PATCH",
          body: JSON.stringify(updates)
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Could not update transaction.");
          }
          return out.data.transaction;
        });
      }
      var db = loadDb();
      var idx = db.transactions.findIndex(function (t) { return t.id === id; });
      if (idx === -1) return resolve(null);
      db.transactions[idx] = Object.assign({}, db.transactions[idx], updates);
      addAuditEntry(db, "Transaction Updated", "Finance", "Updated " + id);
      saveDb(db);
      return resolve(db.transactions[idx]);
    },

    deleteTransaction: function (id) {
      if (App.config.useBackendAuth) {
        return authFetch("/finance/transactions/" + encodeURIComponent(id) + "/", {
          method: "DELETE"
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Could not delete transaction.");
          }
          return { ok: true };
        });
      }
      var db = loadDb();
      db.transactions = db.transactions.filter(function (t) { return t.id !== id; });
      addAuditEntry(db, "Transaction Deleted", "Finance", "Removed " + id);
      saveDb(db);
      return resolve({ ok: true });
    },

    /* Invoices (uses live Django PostgreSQL API when useBackendAuth is true) */
    getInvoicesData: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/invoices/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Access denied to Invoices.");
          }
          var db = loadDb();
          db.invoices = out.data.invoices;
          db.recurringSchedules = out.data.recurringSchedules;
          db.reminderSettings = out.data.reminderSettings;
          db.reminderLog = out.data.reminderLog;
          saveDb(db);
          return out.data;
        });
      }
      var d = loadDb();
      return resolve({
        invoices: d.invoices,
        recurringSchedules: d.recurringSchedules,
        reminderSettings: d.reminderSettings,
        reminderLog: d.reminderLog
      });
    },

    getInvoices: function () {
      return App.api.getInvoicesData().then(function (d) { return d.invoices; });
    },

    createInvoice: function (payload) {
      if (App.config.useBackendAuth) {
        return authFetch("/invoices/", {
          method: "POST",
          body: JSON.stringify(payload)
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Could not create invoice.");
          }
          return out.data.invoice;
        });
      }
      var db = loadDb();
      var item = Object.assign({ id: "GTS-INV-2026-" + Math.floor(100 + Math.random() * 899) }, payload);
      db.invoices.unshift(item);
      addAuditEntry(db, "Invoice Created", "Invoices", "Created " + item.id + " for " + item.clientName);
      saveDb(db);
      return resolve(item);
    },

    updateInvoice: function (id, updates) {
      if (App.config.useBackendAuth) {
        return authFetch("/invoices/" + encodeURIComponent(id) + "/", {
          method: "PATCH",
          body: JSON.stringify(updates)
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Could not update invoice.");
          }
          return out.data.invoice;
        });
      }
      var db = loadDb();
      var idx = db.invoices.findIndex(function (i) { return i.id === id; });
      if (idx === -1) return resolve(null);
      db.invoices[idx] = Object.assign({}, db.invoices[idx], updates);
      addAuditEntry(db, "Invoice Updated", "Invoices", "Updated " + id + " (" + (updates.status || "edited") + ")");
      saveDb(db);
      return resolve(db.invoices[idx]);
    },

    deleteInvoice: function (id) {
      if (App.config.useBackendAuth) {
        return authFetch("/invoices/" + encodeURIComponent(id) + "/", {
          method: "DELETE"
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Could not delete invoice.");
          }
          return { ok: true };
        });
      }
      var db = loadDb();
      db.invoices = db.invoices.filter(function (i) { return i.id !== id; });
      saveDb(db);
      return resolve({ ok: true });
    },

    toggleRecurringSchedule: function (code, active) {
      if (App.config.useBackendAuth) {
        return authFetch("/invoices/recurring/" + encodeURIComponent(code) + "/", {
          method: "PATCH",
          body: JSON.stringify({ active: Boolean(active) })
        });
      }
      var db = loadDb();
      var rec = db.recurringSchedules.find(function (x) { return x.id === code; });
      if (rec) { rec.active = Boolean(active); saveDb(db); }
      return resolve({ ok: true });
    },

    updateReminderSettings: function (patch) {
      if (App.config.useBackendAuth) {
        return authFetch("/invoices/reminders/settings/", {
          method: "PATCH",
          body: JSON.stringify(patch)
        });
      }
      var db = loadDb();
      Object.assign(db.reminderSettings, patch);
      saveDb(db);
      return resolve({ ok: true });
    },

    /* CRM & Clients (uses live Django PostgreSQL API when useBackendAuth is true) */
    getCrmData: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/crm/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Failed to load CRM data.");
          }
          var db = loadDb();
          db.leads = out.data.leads;
          db.clients = out.data.clients;
          saveDb(db);
          return out.data;
        });
      }
      var local = loadDb();
      return resolve({ leads: local.leads, clients: local.clients });
    },

    getClients: function () {
      return App.api.getCrmData().then(function (d) { return d.clients; });
    },

    getLeads: function () {
      return App.api.getCrmData().then(function (d) { return d.leads; });
    },

    createLead: function (payload) {
      if (App.config.useBackendAuth) {
        return authFetch("/crm/leads/", { method: "POST", body: JSON.stringify(payload) }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Could not create lead.");
          }
          return out.data.lead;
        });
      }
      var db = loadDb();
      var lead = Object.assign({ id: makeId("LED") }, payload);
      db.leads.unshift(lead);
      addAuditEntry(db, "Lead Created", "CRM", "Added lead " + lead.company);
      saveDb(db);
      return resolve(lead);
    },

    updateLead: function (id, updates) {
      if (App.config.useBackendAuth) {
        return authFetch("/crm/leads/" + encodeURIComponent(id) + "/", { method: "PATCH", body: JSON.stringify(updates) }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Could not update lead.");
          }
          return out.data.lead;
        });
      }
      var db = loadDb();
      var idx = db.leads.findIndex(function (l) { return l.id === id; });
      if (idx === -1) return resolve(null);
      db.leads[idx] = Object.assign({}, db.leads[idx], updates);
      addAuditEntry(db, "Lead Updated", "CRM", "Updated lead " + db.leads[idx].company);
      saveDb(db);
      return resolve(db.leads[idx]);
    },

    deleteLead: function (id) {
      if (App.config.useBackendAuth) {
        return authFetch("/crm/leads/" + encodeURIComponent(id) + "/", { method: "DELETE" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Permission denied to delete lead.");
          }
          return { ok: true };
        });
      }
      var db = loadDb();
      db.leads = db.leads.filter(function (l) { return l.id !== id; });
      addAuditEntry(db, "Lead Deleted", "CRM", "Deleted lead " + id);
      saveDb(db);
      return resolve({ ok: true });
    },

    addClientNote: function (clientCode, text) {
      if (App.config.useBackendAuth) {
        return authFetch("/crm/clients/" + encodeURIComponent(clientCode) + "/notes/", {
          method: "POST",
          body: JSON.stringify({ text: text })
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Could not add note.");
          }
          return out.data.note;
        });
      }
      var d = loadDb();
      var c = d.clients.find(function (x) { return x.id === clientCode; });
      var note = { id: "N-" + Date.now(), date: "2026-12-29", author: App.api.getSessionUser().name, text: text };
      if (c) { c.notes = c.notes || []; c.notes.unshift(note); saveDb(d); }
      return resolve(note);
    },

    /* Tasks & Projects (uses live Django PostgreSQL API when useBackendAuth is true) */
    getProjectsData: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/projects/tasks/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Failed to load tasks.");
          }
          var db = loadDb();
          db.tasks = out.data.tasks;
          saveDb(db);
          return out.data;
        });
      }
      var d = loadDb();
      return resolve({
        tasks: d.tasks,
        assignableUsers: d.users.filter(function (u) { return u.role !== "Client"; }),
        canAssignTasks: true,
        canApproveDeliverables: true,
        canAssignToAdmins: true
      });
    },

    getTasks: function () {
      return App.api.getProjectsData().then(function (d) { return d.tasks; });
    },

    createTask: function (payload) {
      if (App.config.useBackendAuth) {
        return authFetch("/projects/tasks/", { method: "POST", body: JSON.stringify(payload) }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not create task.");
          }
          return out.data.task;
        });
      }
      var db = loadDb();
      var t = Object.assign({ id: makeId("TSK"), subtasks: [], links: [], comments: [] }, payload);
      db.tasks.unshift(t);
      saveDb(db);
      return resolve(t);
    },

    updateTask: function (id, updates) {
      if (App.config.useBackendAuth) {
        return authFetch("/projects/tasks/" + encodeURIComponent(id) + "/", { method: "PATCH", body: JSON.stringify(updates) }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not update task.");
          }
          return out.data.task;
        });
      }
      var db = loadDb();
      var idx = db.tasks.findIndex(function (t) { return t.id === id; });
      if (idx === -1) return resolve(null);
      db.tasks[idx] = Object.assign({}, db.tasks[idx], updates);
      saveDb(db);
      return resolve(db.tasks[idx]);
    },

    deleteTask: function (id) {
      if (App.config.useBackendAuth) {
        return authFetch("/projects/tasks/" + encodeURIComponent(id) + "/", { method: "DELETE" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not delete task.");
          }
          return { ok: true };
        });
      }
      var db = loadDb();
      db.tasks = db.tasks.filter(function (t) { return t.id !== id; });
      saveDb(db);
      return resolve({ ok: true });
    },

    addTaskComment: function (id, text) {
      if (App.config.useBackendAuth) {
        return authFetch("/projects/tasks/" + encodeURIComponent(id) + "/comments/", { method: "POST", body: JSON.stringify({ text: text }) }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not post comment.");
          }
          return out.data.comment;
        });
      }
      return resolve({ author: App.api.getSessionUser().name, text: text, timestamp: nowTimestamp() });
    },

    updateTaskStatus: function (id, status) {
      return App.api.updateTask(id, { status: status });
    },

    /* Team & Capacity (live computed from Supabase Users & Tasks) */
    getTeamCapacity: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/projects/team-capacity/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Access denied to Team & Capacity.");
          }
          return out.data;
        });
      }
      var db = loadDb();
      var members = db.users.filter(function (u) { return u.role !== "Client"; }).map(function (m) {
        var my = db.tasks.filter(function (t) { return t.assigneeId === m.id; });
        var hrs = my.reduce(function (s, t) { return s + Number(t.hoursLogged || 0); }, 0);
        return {
          id: m.id,
          name: m.name,
          role: m.role,
          title: m.title,
          initials: m.initials,
          weeklyCapacity: m.weeklyCapacity || 40,
          assignedTasks: my.length,
          openTasks: my.filter(function (t) { return t.status !== "Approved" && t.status !== "Completed"; }).length,
          completedTasks: my.filter(function (t) { return t.status === "Approved" || t.status === "Completed"; }).length,
          hoursLogged: hrs,
          utilizationPct: Math.min(100, Math.round((hrs / (m.weeklyCapacity || 40)) * 100)),
          overCapacity: hrs > (m.weeklyCapacity || 40),
          avgRevisions: m.avgRevisions || 0,
          onTimeRate: m.onTimeRate || 100
        };
      });
      return resolve({ members: members, summary: { totalMembers: members.length } });
    },

    updateMemberCapacity: function (userId, weeklyCapacity) {
      if (App.config.useBackendAuth) {
        return authFetch("/projects/team-capacity/" + encodeURIComponent(userId) + "/", {
          method: "PATCH",
          body: JSON.stringify({ weeklyCapacity: Number(weeklyCapacity) })
        }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not update capacity.");
          }
          return out.data;
        });
      }
      return resolve({ ok: true });
    },

    /* Proposals & Contracts (uses live Django PostgreSQL API when useBackendAuth is true) */
    getProposalsData: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/proposals/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Access denied to Proposals & Contracts.");
          }
          var db = loadDb();
          db.proposals = out.data.documents;
          saveDb(db);
          return out.data;
        });
      }
      var d = loadDb();
      return resolve({ documents: d.proposals, defaultClauses: [], contractTypes: [], letterhead: null });
    },

    getProposals: function () {
      return App.api.getProposalsData().then(function (d) { return d.documents; });
    },

    createProposal: function (payload) {
      if (App.config.useBackendAuth) {
        return authFetch("/proposals/", { method: "POST", body: JSON.stringify(payload) }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not create document.");
          }
          return out.data.document;
        });
      }
      return resolve(payload);
    },

    updateProposal: function (code, updates) {
      if (App.config.useBackendAuth) {
        return authFetch("/proposals/" + encodeURIComponent(code) + "/", { method: "PATCH", body: JSON.stringify(updates) }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not update document.");
          }
          return out.data.document;
        });
      }
      return resolve(updates);
    },

    deleteProposal: function (code) {
      if (App.config.useBackendAuth) {
        return authFetch("/proposals/" + encodeURIComponent(code) + "/", { method: "DELETE" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not delete document.");
          }
          return { ok: true };
        });
      }
      return resolve({ ok: true });
    },

    downloadProposalDocx: function (code) {
      var token = localStorage.getItem(App.config.accessTokenKey) || "";
      return fetch(App.config.apiBaseUrl + "/proposals/" + encodeURIComponent(code) + "/export-docx/", {
        method: "GET",
        headers: token ? { "Authorization": "Bearer " + token } : {}
      }).then(function (res) {
        if (!res.ok) throw new Error("Failed to generate Word document (HTTP " + res.status + ").");
        return res.blob();
      }).then(function (blob) {
        var url = URL.createObjectURL(blob);
        var a = document.createElement("a");
        a.href = url;
        a.download = "Glonetech_" + code + ".docx";
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
      });
    },

    uploadLetterhead: function (file, topMarginInches, bottomMarginInches) {
      var token = localStorage.getItem(App.config.accessTokenKey) || "";
      var fd = new FormData();
      fd.append("file", file);
      fd.append("topMarginInches", String(topMarginInches || 1.65));
      fd.append("bottomMarginInches", String(bottomMarginInches || 1.05));
      return fetch(App.config.apiBaseUrl + "/proposals/letterhead/", {
        method: "POST",
        headers: token ? { "Authorization": "Bearer " + token } : {},
        body: fd
      }).then(function (res) {
        return res.json().then(function (data) {
          if (!res.ok || !data.ok) throw new Error(data.error || "Letterhead upload failed.");
          return data.letterhead;
        });
      });
    },

    /* Digital Asset Library (live Django PostgreSQL API) */
    getAssets: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/assets/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Access denied to Asset Library.");
          var db = loadDb();
          db.assets = out.data.assets;
          saveDb(db);
          return out.data.assets;
        });
      }
      return resolve(loadDb().assets);
    },

    createAsset: function (payload) {
      if (App.config.useBackendAuth) {
        return authFetch("/assets/", { method: "POST", body: JSON.stringify(payload) }).then(function (out) {
          if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not create asset.");
          return out.data.asset;
        });
      }
      return resolve(payload);
    },

    updateAsset: function (code, updates) {
      if (App.config.useBackendAuth) {
        return authFetch("/assets/" + encodeURIComponent(code) + "/", { method: "PATCH", body: JSON.stringify(updates) }).then(function (out) {
          if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not update asset.");
          return out.data.asset;
        });
      }
      return resolve(updates);
    },

    deleteAsset: function (code) {
      if (App.config.useBackendAuth) {
        return authFetch("/assets/" + encodeURIComponent(code) + "/", { method: "DELETE" }).then(function (out) {
          if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not delete asset.");
          return { ok: true };
        });
      }
      return resolve({ ok: true });
    },

    /* Storyboards (live Django PostgreSQL API) */
    getStoryboards: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/storyboards/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not load storyboards.");
          return out.data.storyboards;
        });
      }
      return resolve([]);
    },

    getStoryboard: function (code) {
      return authFetch("/storyboards/" + encodeURIComponent(code) + "/", { method: "GET" }).then(function (out) {
        if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Storyboard not found.");
        return out.data.storyboard;
      });
    },

    createStoryboard: function (payload) {
      return authFetch("/storyboards/", { method: "POST", body: JSON.stringify(payload) }).then(function (out) {
        if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not create storyboard.");
        return out.data.storyboard;
      });
    },

    updateStoryboard: function (code, updates) {
      return authFetch("/storyboards/" + encodeURIComponent(code) + "/", { method: "PATCH", body: JSON.stringify(updates) }).then(function (out) {
        if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not update storyboard.");
        return out.data.storyboard;
      });
    },

    deleteStoryboard: function (code) {
      return authFetch("/storyboards/" + encodeURIComponent(code) + "/", { method: "DELETE" }).then(function (out) {
        if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not delete storyboard.");
        return { ok: true };
      });
    },

    createStoryboardFrame: function (code, payload) {
      return authFetch("/storyboards/" + encodeURIComponent(code) + "/frames/", { method: "POST", body: JSON.stringify(payload) }).then(function (out) {
        if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not add frame.");
        return out.data.frame;
      });
    },

    updateStoryboardFrame: function (code, frameId, updates) {
      return authFetch("/storyboards/" + encodeURIComponent(code) + "/frames/" + encodeURIComponent(frameId) + "/", { method: "PATCH", body: JSON.stringify(updates) }).then(function (out) {
        if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not update frame.");
        return out.data.frame;
      });
    },

    deleteStoryboardFrame: function (code, frameId) {
      return authFetch("/storyboards/" + encodeURIComponent(code) + "/frames/" + encodeURIComponent(frameId) + "/", { method: "DELETE" }).then(function (out) {
        if (!out.ok || !out.data.ok) throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not delete frame.");
        return { ok: true };
      });
    },

    reorderStoryboardFrames: function (code, frameIds) {
      return authFetch("/storyboards/" + encodeURIComponent(code) + "/reorder/", { method: "POST", body: JSON.stringify({ frameIds: frameIds }) });
    },
    getUsers: function () { return resolve(loadDb().users); },
    getAuditLogs: function () {
      if (App.config.useBackendAuth) {
        return authFetch("/auth/audit-logs/", { method: "GET" }).then(function (out) {
          if (!out.ok || !out.data.ok) {
            throw new Error((out.data && (out.data.detail || out.data.error)) || "Failed to load audit logs.");
          }
          return out.data.logs;
        });
      }
      return resolve(loadDb().auditLogs);
    },

    /* Contents Calendar (live Django PostgreSQL API) */
    getCalendarData: function () {
      return authFetch("/calendar/", { method: "GET" }).then(function (out) {
        if (!out.ok || !out.data.ok) {
          throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not load contents calendar.");
        }
        return out.data;
      });
    },

    createCalendarItem: function (payload) {
      return authFetch("/calendar/", { method: "POST", body: JSON.stringify(payload) }).then(function (out) {
        if (!out.ok || !out.data.ok) {
          throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not create calendar item.");
        }
        return out.data.item;
      });
    },

    updateCalendarItem: function (code, updates) {
      return authFetch("/calendar/" + encodeURIComponent(code) + "/", { method: "PATCH", body: JSON.stringify(updates) }).then(function (out) {
        if (!out.ok || !out.data.ok) {
          throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not update calendar item.");
        }
        return out.data.item;
      });
    },

    deleteCalendarItem: function (code) {
      return authFetch("/calendar/" + encodeURIComponent(code) + "/", { method: "DELETE" }).then(function (out) {
        if (!out.ok || !out.data.ok) {
          throw new Error((out.data && (out.data.error || out.data.detail)) || "Could not delete calendar item.");
        }
        return { ok: true };
      });
    }
  };
})();
