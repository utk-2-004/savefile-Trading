# index.css

## ELI5 Summary
This is the master design rulebook for the application. It holds all the colors, animations, and stylistic rules so that buttons, backgrounds, and texts look exactly the same—and very beautiful—everywhere on the website.

## Industry-Level Documentation

### 1. Overview
`index.css` is the global stylesheet for the application. It initializes Tailwind CSS utilities, defines CSS Custom Properties (variables) for the design system (brand colors, surface colors, text colors), executes browser resets, and creates custom keyframe animations and utility classes used across React components.

### 2. Nomenclature & Structure
- **Design Tokens**: Centralized via CSS variables (`:root`) for easy theme management.
- **Resets**: Standard box-sizing and typography resets.
- **Keyframes**: Custom `@keyframes` blocks defining complex motion graphics.
- **Utility Classes**: Custom `.animate-*` classes bridging CSS animations into Tailwind-compatible utilities.

### 3. Dependencies & Imports
- `@import "tailwindcss";`: Imports the Tailwind CSS core framework (v4+ style import).

### 4. Key Components / Functions / Classes
- **Root Variables (`:root`)**: Defines `--color-bg`, `--color-primary`, `--font-sans`, etc., establishing the dark-theme aesthetic and providing consistency.
- **Scrollbar Styling**: Customizes webkit scrollbars for a sleek, dark-themed appearance (`::-webkit-scrollbar`).
- **Animations (`@keyframes`)**: 
  - `orb-pulse`: Complex scaling/translating for background aesthetic elements.
  - `card-float`: 3D transform rotation for floating UI elements.
  - `shimmer-slide`: Loading skeleton animation.
- **Glassmorphism (`.glass`)**: Defines a reusable backdrop-blur utility for layered UI aesthetics.
- **Glow Shadows (`.shadow-primary`)**: Box-shadow definitions for glowing UI emphasis.

### 5. Execution Flow / Logic
1. The stylesheet is parsed by the browser during the execution of `main.jsx`.
2. Tailwind utilities are generated and injected.
3. CSS custom properties establish the color scheme and fonts on the `:root` element.
4. Global reset rules fix margin, padding, and `box-sizing`.
5. Reusable utility classes (like `.glass`, `.text-gradient`, `.animate-fade-in`) become available globally to any React component throughout the app's lifecycle.
