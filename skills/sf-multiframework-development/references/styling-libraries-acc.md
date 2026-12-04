# Styling, third-party libraries, Agentforce Conversation Client

Sources: `mfw-styling`, `mfw-third-party-libraries`, `reactdev-acc`, plus the ACC part of `mfw-setup`.

## Styling

React apps can't use Lightning base components or `lightning/*`, so they don't get SLDS styling for free. The docs (refreshed 2026-12-04) now make **Design System React (DSR)**, `@salesforce/design-system-react`, the **primary path**. It provides accessible, localization-friendly React components that implement SLDS 2. Order of preference:

1. **DSR components**, customized only through **SLDS 2 styling hooks** (the SLDS 2 Styling API: color, spacing, typography, themes). Don't override component internals or depend on their markup.
2. **Direct SLDS 2 CSS + blueprints** only when DSR has no equivalent component. Your team then owns the markup, behavior, accessibility and updates.
3. **Another library (shadcn, Radix)**: map its theme to SLDS 2 styling hooks for a Salesforce look. This covers styling only, not SLDS behavior or accessibility.
4. A custom visual system only when the app doesn't need to look like Salesforce.

### DSR release lines

| Release line | npm tag | React | SLDS | Status |
|---|---|---|---|---|
| DSR v11+ | `@alpha` | 19.2 or later | SLDS 2 | alpha |
| DSR v0.10.x | `@latest` | 16.8 or later | SLDS 1 | stable |

- v11+ is **alpha** and **not a drop-in upgrade** from v0.10.x (breaking component/API changes). Pin and test the exact version before production use.
- Don't assume v0.10.x works with React 19. Validate components against your exact React version.
- Version matrix: <https://github.com/salesforce/design-system-react#versions>.

### DSR v11+ (alpha) with SLDS 2: setup

```bash
npm install @salesforce/design-system-react@alpha
```

`src/main.tsx`: import the SLDS 2 CSS and set the color scheme on `<body>`:

```tsx
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "@salesforce-ux/design-system-2/dist/css/bundled/slds2.cosmos.css";
import "./index.css";
import App from "./App";

document.body.classList.add("slds-color-scheme--system");

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
```

`src/App.tsx`:

```tsx
import { Button } from "@salesforce/design-system-react";

export default function App() {
  return (
    <main className="slds-p-around_medium">
      <Button label="Edit" variant="brand" />
    </main>
  );
}
```

`src/index.css`: `body { margin: 0; }`.

Use the component API for structure and behavior. Don't copy SLDS blueprint markup into React when DSR has the component.

### SLDS blueprints (fallback only)

```tsx
<section>
  <div className="flex flex-wrap gap-2">
    <button className="slds-button slds-button_neutral">Neutral</button>
    <button className="slds-button slds-button_brand">Brand</button>
  </div>
</section>
```

### DSR icons

```tsx
import { Icon, IconSettings } from "@salesforce/design-system-react";
export default function MyReactIcon() {
  return (
    <IconSettings iconPath="/assets/icons">
      <Icon assistiveText={{ label: name }} category="utility" name="edit" size="small" />
    </IconSettings>
  );
}
```

> The material below (shadcn `global.css` theming, the lightning-card → shadcn conversion) was dropped from the official styling page on 2026-12-04. It still works for apps that already use shadcn, but for a Salesforce look the docs now say to map the shadcn theme to SLDS 2 styling hooks.

### shadcn + Tailwind (styling is global; component source is copied into your project)

```tsx
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
```

`global.css` is the design-system entry point. Change the token values to rebrand without touching components:

```css
/* global.css */
@import "tailwindcss";
@layer base {
  html,
  body,
  #root {
    @apply min-h-screen;
  }
  body {
    @apply antialiased bg-white;
  }
}
@import "tw-animate-css";
@import "shadcn/tailwind.css";

:root {
  --radius: 0.625rem;
  --background: oklch(1 0 0);
  --foreground: oklch(0.145 0 0);
  --primary: oklch(0.205 0 0);
  --border: oklch(0.922 0 0);
}

.dark {
  --background: oklch(0.145 0 0);
  --foreground: oklch(0.985 0 0);
}

@theme inline {
  --color-background: var(--background);
  --color-foreground: var(--foreground);
}
```

`@layer base` holds app-wide defaults (min-h-screen, antialiasing, borders, focus outlines, base bg/text). `@theme inline` maps tokens to utilities (`bg-background`, `text-foreground`, `border-border`).

### LWC → shadcn conversion

Converting goes from template/slot-driven to composition-driven: `lightning-card` (title, `slot="actions"`, `slot="footer"`) becomes `Card`, `CardHeader`, `CardTitle`, `CardDescription`, `CardContent`, `CardFooter`.

```tsx
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Building2 } from "lucide-react"; // ≈ standard:account

export default function AccountCard() {
  return (
    <Card className="w-[400px]">
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <div className="flex items-center gap-2">
          <Building2 className="h-5 w-5 text-blue-600" />
          <div>
            <CardTitle className="text-lg font-bold">Account Details</CardTitle>
            <CardDescription>Customer Tier: Gold</CardDescription>
          </div>
        </div>
        <Button variant="outline" size="sm">Edit</Button> {/* replaces slot="actions" */}
      </CardHeader>
      <CardContent>
        <div className="space-y-1">
          <p className="text-sm">Account Name: Acme Corp</p>
          <p className="text-sm">Industry: Technology</p>
        </div>
      </CardContent>
      <CardFooter className="border-t pt-4">
        <p className="text-xs text-muted-foreground">Last Updated: March 2026</p>
      </CardFooter>
    </Card>
  );
}
```

To make shadcn look like Lightning:
- **Radius**: SLDS 1 uses 4px/0.25rem; SLDS 2 uses 15rem (pill); shadcn's default is 0.5rem.
- **Focus ring**: brand blue around `#0176d3`.
- **Secondary**: SLDS light gray `#f3f3f3`; shadcn's `secondary` is darker.
- Layout: use Tailwind utilities (flex/grid) instead of SLDS utility classes.

## Third-party JavaScript libraries (CSP)

The app runs under a CSP that **blocks scripts from external domains** (e.g. an analytics `<script src="https://...">` snippet). Serve the library **and everything it loads** from Salesforce so it counts as first-party. If a loader pulls more files at runtime (e.g. jQuery), serve those from Salesforce too and point the loader at them.

Adding the domain to **Trusted URLs** in Setup or to Experience Builder CSP settings **does not** allow the script in a UIBundle.

| Option | App types | Updating it |
|---|---|---|
| Bundle with the app (npm / copy into the project so the build includes it) | Internal **and** external | Rebuild + redeploy the UIBundle |
| Static resource | **External only** | Update without redeploying the bundle |

**Internal apps must bundle.** For external apps, upload each file as a static resource (Setup or `StaticResource` metadata) and load it from the site URL:

```text
SITE_DOMAIN/SITE_PATH_PREFIX/sfsites/c/resource/RESOURCE_NAME
```

```html
<script src="https://MyDomainName.my.site.com/shop/sfsites/c/resource/gtagloader"></script>
```

## Agentforce Conversation Client (ACC) in React (internal apps)

For an **external** React app with a **Service Agent**, use Enhanced Chat v2 instead. For a standalone app hosted outside Salesforce, see the ACC Developer Guide. To open/close the native side panel from an LWC, use the ACC API (`lightning/accApi`). The separate `agentforce-conversation-client` skill covers those cases in depth.

ACC is built on Lightning Out 2.0 as an LWC Interface (LWCI). It provides token streaming with progress status, a floating action button (FAB) entry point with a welcome message, Lightning Types rendering (input/output/list/picklist, standard and custom), dynamic UI from planner responses, brand styling hooks and SDK style tokens, and **inline mode** (renders inside a parent container).

### Org setup

1. At least one **Agentforce Employee Agent** with topics and actions; Setup → **Agentforce Agents** → enable the **Agentforce** preference.
2. Setup → **My Domain** → Routing and Policies: **deselect "Require first-party use of Salesforce cookies"** (needed for session persistence).
3. Setup → **Session Settings** → **Trusted Domains for Inline Frames** → **Add Domain**: your app's origin, e.g. `http://localhost:5173` for dev. iFrame type **Lightning Out**.

### Manual integration (`@salesforce/agentforce-conversation-client`)

The prose in the docs says `createAccWidget`; the code (and the ACC SDK) uses `embedAgentforceClient`.

```tsx
import { useEffect, useRef } from "react";
import { embedAgentforceClient } from "@salesforce/agentforce-conversation-client";

export function AgentforceConversation() {
  const containerRef = useRef<HTMLDivElement>(null); // docs sample is mangled as `useRef < HTMLDivElement > null`

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    embedAgentforceClient({
      container,
      frontdoorUrl: "https://...", // only when embedding outside Salesforce / no org session
      agentforceClientConfig: {
        agentId: "YOUR_AGENT_ID",            // required
        agentLabel: "Support",               // optional
        renderingConfig: { mode: "floating" }, // or "inline" + width/height
      },
    });

    return () => {
      container.replaceChildren();
    };
  }, []);

  // For mode "inline", give the wrapper a real height (flex parent or fixed height)
  return <div ref={containerRef} style={{ width: "100%", height: "100%" }} />;
}
```

Agentforce Vibes can also add ACC from a prompt (it updates `index.tsx` and installs the npm dependency) and restyle it through the SDK's style tokens.
