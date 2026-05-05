# ProtectedRoute.jsx

## ELI5 Summary
Think of this as the security guard at the door of a VIP club. Before it lets you into any page (like the Dashboard), it checks to see if you are logged in. If you aren't, it immediately redirects you back to the login page.

## Industry-Level Documentation

### 1. Overview
`ProtectedRoute.jsx` is a higher-order router component used to enforce authentication checks on specific React Router paths. It blocks unauthenticated access to the application's core features by evaluating the global authentication state before rendering its children.

### 2. Nomenclature & Structure
- **Route Wrapper**: Wraps around standard React DOM `Route` components to act as a middleware guard.

### 3. Dependencies & Imports
- **react-router-dom**: `Navigate` to force client-side redirects without reloading the window.
- **Store**: `useAuthStore` from `../stores/authStore` to access session data.

### 4. Key Components / Functions / Classes

#### `ProtectedRoute({ children })`
- **Purpose**: Validates user session before rendering child components.
- **Parameters / Props**:
  - `children` (React Node): The components to render if authentication is successful.
- **Returns**: Either a loading spinner, a `<Navigate>` redirect component, or the `children`.

### 5. Execution Flow / Logic
1. The component mounts and immediately extracts `user` and `loading` states from the Zustand `useAuthStore`.
2. If `loading` is true (meaning the app is currently checking the server for a valid session token), it renders a full-screen loading spinner.
3. Once `loading` finishes:
   - If `user` is falsy (no session exists), it returns `<Navigate to="/login" replace />`, kicking the user back to the login screen and replacing the history state so they cannot click "Back" to bypass it.
   - If `user` is truthy, it returns `children`, mounting the protected route layout or page.
