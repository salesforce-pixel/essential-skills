# Style React Apps with SLDS 2

Use Design System React (DSR), the `@salesforce/design-system-react` package, as the primary way to build Salesforce-style user interfaces in React apps. React apps don't support Lightning base components or `lightning/*` modules, so they don't provide built-in SLDS styling. DSR fills that gap with React components that implement Salesforce Lightning Design System 2 (SLDS 2). This open-source component library provides accessible, localization-friendly implementations of SLDS 2 components. Import and compose DSR components in the same way that you use other React component libraries.

## DSR Release Status and Support

DSR has two release lines. This topic focuses on DSR v11+ (alpha) and SLDS 2.

| Release Line | Npm Tag   | React Support       | SLDS Support | Status |
| ------------ | --------- | ------------------- | ------------ | ------ |
| DSR v11+     | `@alpha`  | React 19.2 or later | SLDS 2       | alpha  |
| DSR v0.10.x  | `@latest` | React 16.8 or later | SLDS 1       | stable |

- DSR v11+ (alpha) includes software licensed under the [BSD 3-Clause License](https://opensource.org/license/bsd-3-clause). Pin and test the exact version your app uses before adopting it in production, because alpha releases can include breaking changes.
- DSR v11+ (alpha) isn't a drop-in upgrade from v0.10.x, because it includes breaking component and API changes.
- See the [DSR version matrix](https://github.com/salesforce/design-system-react#versions) and [v11 changelog](https://github.com/salesforce/design-system-react/blob/master/CHANGELOG.md) for current requirements and breaking changes.
- The stable DSR v0.10.x release remains available and uses SLDS 1 and React 16.8 or later.

:::note
If your app uses React 16.8 or later, compatibility with every later React release isn't guaranteed. Components that depend on legacy React APIs can fail when those APIs are removed. Don't assume that DSR v0.10.x is compatible with React 19. Validate your app's components against your exact React version.
:::

## Use DSR as the Primary React Path

Use DSR instead of recreating SLDS markup and behavior in custom React components. Start with DSR components, then use SLDS 2 styling hooks to style the components for your React app.

Choose DSR when your React app needs to:

- Match Salesforce visual patterns.
- Use SLDS 2 components and themes in a React component model.
- Feature accessible UI without having to implement common component behavior and markup from scratch.
- Incorporate app code that's focused on product-specific composition without your needing to recreate primitive design system components.

This example shows how to add a button to an app with DSR v11+ (alpha) and SLDS 2.

1. Install DSR v11+ (alpha).

   ```bash
   npm install @salesforce/design-system-react@alpha
   ```

2. Configure the app entry point, add a button to the app, and reset the page margin.

   In `src/main.tsx`, import the SLDS 2 CSS, add the `color-scheme` class to the page body, and render your app.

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

   In `src/App.tsx`, import the DSR `Button` component and add it to the app UI.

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

   In `src/index.css`, add a small global CSS reset that sets the body margin to 0.

   ```css
   body {
     margin: 0;
   }
   ```

Use the component API for structure and behavior. Avoid copying SLDS blueprint markup into React components when DSR provides an equivalent component.

## Style React Components with SLDS 2 Styling Hooks

Use the SLDS 2 Styling API to customize DSR components for your app. Styling hooks support controlled changes to visual properties such as color, spacing, and typography without overriding component CSS or modifying the components themselves.

Use styling hooks when you need to:

- Apply a supported theme.
- Customize supported component styling while retaining SLDS 2 structure and behavior.

Keep styling customizations scoped to the documented hooks. Avoid overriding component internals or relying on a component's internal markup, because these changes can break when components are updated and can compromise accessibility.

## Choose Another Approach

Use direct SLDS 2 CSS and component blueprints only when DSR doesn't provide the component or interaction that your app requires. With this approach, your team owns the React markup, interaction behavior, accessibility implementation, and ongoing updates.

If your app uses another component library, such as shadcn or Radix, map its theme to SLDS 2 styling hooks when you need Salesforce-aligned styling. This approach gives your existing components the same styling without a major rewrite, but it covers styling only. DSR components implement SLDS 2 designs, behavior, and accessibility, and are updated as SLDS evolves, so your team doesn't have to build and maintain those components itself.

Build a custom visual system only when the app doesn't need to match Salesforce visual patterns.

## See Also

- [Design System React (DSR)](https://github.com/salesforce/design-system-react/blob/master/README.md)
- [Multi-Framework Recipes](https://github.com/trailheadapps/multiframework-recipes)
- [Salesforce Lightning Design System 2](https://www.lightningdesignsystem.com/)
- [SLDS 2 Styling API](https://www.lightningdesignsystem.com/2e1ef8501/p/58769a-lightning-design-system-2)
