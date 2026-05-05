# main.jsx

## ELI5 Summary
This is the starting point of the entire website. Think of it like turning the key in a car's ignition—it boots up the React engine, grabs the main webpage container, and loads up the whole application so you can start interacting with it.

## Industry-Level Documentation

### 1. Overview
`main.jsx` is the primary entry point for the React application. It is responsible for mounting the root React component (`<App />`) into the actual HTML DOM. It initializes the React lifecycle, enforces strict mode, and injects global styles.

### 2. Nomenclature & Structure
- Uses standard React 18+ DOM rendering approach (`createRoot`).
- Wraps the application in `<StrictMode>` to highlight potential problems in the application during development.

### 3. Dependencies & Imports
- `react`: Imports `StrictMode` for development-time checks.
- `react-dom/client`: Imports `createRoot` for rendering the React tree.
- `./index.css`: Injects global CSS, including Tailwind CSS definitions and custom animations.
- `./App.jsx`: The root component encompassing the entire application logic and routing.

### 4. Key Components / Functions / Classes
#### `createRoot(document.getElementById('root')).render(...)`
- **Purpose**: Initializes the React app and attaches it to the `<div id="root">` element in `index.html`.
- **Parameters / Props**: Takes the root DOM node.
- **Returns / State**: Instantiates the React application in the browser DOM.

### 5. Execution Flow / Logic
1. The browser loads `index.html` and executes the bundled JavaScript starting here.
2. Global styles from `index.css` are imported and applied to the document.
3. `createRoot` targets the HTML element with the ID `root`.
4. It calls `.render()` to inject the `<App />` component, wrapped securely inside `<StrictMode>`.
