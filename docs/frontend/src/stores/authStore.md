# authStore.js

## ELI5 Summary
This is the brain that remembers who is logged in. When you sign in, it holds onto your email and your special "access key" so you don't have to log in again every time you change a page. If you log out, it forgets everything and locks the doors.

## Industry-Level Documentation

### 1. Overview
`authStore.js` is a global state management slice powered by `zustand`. It wraps the `@supabase/supabase-js` authentication client, providing a reactive, application-wide source of truth for the user's session status.

### 2. Nomenclature & Structure
- **Store Hook**: Exported as `useAuthStore`.
- **Reactive State**: `user`, `session`, and `loading` are reactive properties that any React component can subscribe to.

### 3. Dependencies & Imports
- **Zustand**: `create` for generating the React hook store.
- **Supabase**: `supabase` singleton from `../lib/supabaseClient`.

### 4. Key Components / Functions / Classes

#### `initialize()`
- **Purpose**: Called once at application startup (typically inside `App.jsx`). It immediately fetches the current local session and registers an `onAuthStateChange` listener with Supabase to automatically handle token refreshes or external logouts.

#### `login(email, password)`
- **Purpose**: Authenticates the user via Supabase. On success, it mutates the Zustand store with the returned `user` and `session` objects.

#### `signup(email, password, metadata)`
- **Purpose**: Registers a new user. It injects custom `metadata` (like `full_name`, `dob`, `phone`) directly into the Supabase Auth payload, which is stored securely in the Supabase user identity object.

#### `logout()`
- **Purpose**: Instructs Supabase to invalidate the current session tokens and clears the Zustand store.

### 5. Execution Flow / Logic
1. React components call `useAuthStore((s) => s.user)`. If `loading` is true, components typically render a spinner.
2. `App.jsx` calls `useAuthStore.getState().initialize()`.
3. The store queries the local storage (managed by Supabase under the hood) for a valid JWT. If found, it populates `session` and `user`.
4. The `onAuthStateChange` listener remains active. If the JWT expires and fails to refresh, Supabase fires a `SIGNED_OUT` event, and this store automatically sets `user: null`, instantly logging the user out across all React components.
