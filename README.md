# Glonetech Solutions: Internal Management Software (Frontend Prototype)

This is a frontend-only interactive prototype for **Glonetech Solutions**, a remote media and creative agency. It runs directly in the browser with pure HTML5, CSS3, and Vanilla JavaScript (ES6+) using zero build steps, zero bundlers, and zero backend servers.

## How to Run Locally

1. Open the project folder in VS Code and launch `index.html` with the **Live Server** extension, or start any simple static server from this root folder:
   ```
   python -m http.server 8000
   ```
2. Visit `http://localhost:8000/index.html` in your browser.
3. All data persists locally in `localStorage` under the `glonetech_` prefix. Use the **Reset Demo Data** button in the top bar menu or sidebar footer at any time to restore the initial dataset.

## Brand Logo Setup (PNG Files)

The interface already includes real `<img>` elements pointing to relative paths inside the `assets/` folder. Drop your transparent PNG files directly into `assets/` using these exact filenames:

| File Path | Where It Appears | Recommended Dimensions |
| :--- | :--- | :--- |
| `assets/logo.png` | Expanded sidebar header, login card (`index.html`), password reset (`reset-password.html`), branded invoice preview, and client portal header | 360px to 480px wide by 72px to 96px tall (transparent PNG, crisp horizontal wordmark) |
| `assets/logo-icon.png` | Collapsed icon-only sidebar rail (desktop) | 96px by 96px or 128px by 128px (transparent PNG, square mark) |

If either file is missing, a clean fallback badge and wordmark are shown automatically so alignment never breaks.

## Project Structure

Every HTML page lives directly in the project root folder alongside `index.html`, so every page shares identical relative asset paths with zero `../` references.

```
glonetech-frontend/
  index.html
  reset-password.html
  dashboard.html
  finance.html
  invoices.html
  crm.html
  proposals.html
  projects.html
  team.html
  assets.html
  admin.html
  portal.html
  README.md
  assets/
    logo.png (add your file here)
    logo-icon.png (add your file here)
  css/
    tokens.css
    layout.css
    components.css
  js/
    mock-data.js
    api.js
    layout.js
```

## Architecture Notes for Future Django Integration

- **Global Namespace (`window.App`):** All scripts load as classic `<script>` tags attached to `window.App` to avoid ES module CORS restrictions on local static loading.
- **Data Layer (`js/api.js`):** All reads and writes go through async Promise-based methods on `App.api`. Replacing `js/api.js` with real `fetch()` calls to a Python/Django REST API requires no changes to the HTML pages.
- **Currency Configuration:** Centralized in `js/mock-data.js` (`App.config.currencySymbol`). Default is `$` and can be switched to `₦` in one place.
- **Security Note:** Login checks, forced password resets, and role-based UI hiding (`UI Preview Mode: Switch Role`) are frontend simulations only. Production enforcement will be handled server-side by the Django backend.
