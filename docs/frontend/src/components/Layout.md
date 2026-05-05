# Layout.jsx

## ELI5 Summary
This is the frame around the picture. It provides the top navigation bar with your profile icon and the side menu that lets you jump between Dashboard, Trading Bots, and Settings. It stays on your screen while only the content in the middle changes.

## Industry-Level Documentation

### 1. Overview
`Layout.jsx` serves as the primary structural shell for authenticated routes. It implements a responsive sidebar navigation menu, a sticky top header, and an overlay backdrop for mobile views. It also manages user session actions (e.g., logging out) and dictates the scroll behavior of the application viewport.

### 2. Nomenclature & Structure
- **Navigation Constants**: `NAV_MENU` defines the array of sidebar links, their paths, and associated icons. `PAGE_TITLES` maps URL paths to human-readable titles.
- **Shell Architecture**: The component uses a flexbox layout where the sidebar (`<aside>`) is fixed, and the main content area (`<main>`) is flexible and contains the React Router `<Outlet />`.

### 3. Dependencies & Imports
- **React**: `useState`, `useEffect` for managing sidebar toggle state and event listeners.
- **Routing**: `NavLink`, `Outlet`, `useNavigate`, `useLocation` from `react-router-dom`.
- **State Management**: `useAuthStore` to access user session data and the logout method.
- **Icons**: Icons imported from `lucide-react`.
- **Notifications**: `toast` from `react-hot-toast`.

### 4. Key Components / Functions / Classes

#### `Layout()`
- **Purpose**: The main functional component rendering the application shell.
- **State**: `open` (boolean) tracks whether the mobile sidebar is expanded or collapsed.

#### `handleLogout()`
- **Purpose**: Asynchronous function that triggers the `logout()` method in the auth store, displays a success toast, and redirects the user to the `/login` route.

### 5. Execution Flow / Logic
1. **Mounting**: The component registers event listeners (`Escape` key to close sidebar) and sets up a `useEffect` to close the sidebar automatically upon route changes.
2. **Sidebar Mechanics**: 
   - On desktop, the sidebar is hidden by default (or toggled via the hamburger menu, depending on screen size logic; here it acts as an off-canvas menu for all sizes but is stylized for modern viewports).
   - When `open` is true, a blurred backdrop is rendered and the body scroll is locked to prevent background scrolling.
3. **Routing Hook**: The component uses `useLocation` to determine the current path, matches it against `PAGE_TITLES`, and dynamically updates the header text.
4. **Content Injection**: The `<Outlet />` component tells React Router where to render the child route (e.g., `DashboardPage`, `LiveTradingPage`), ensuring the layout persists across navigations without remounting.
