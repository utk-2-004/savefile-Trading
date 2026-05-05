# LoginPage.jsx

## ELI5 Summary
This is the security gate of the application. It’s where you enter your email and password to access your account, or where you fill out a form with your name, birthdate, and phone number to create a brand-new account.

## Industry-Level Documentation

### 1. Overview
`LoginPage.jsx` handles user authentication (Sign In) and registration (Sign Up). It interfaces directly with the application's global authentication store (powered by Supabase) to establish sessions. It features extensive client-side validation and highly stylized, animated background layers.

### 2. Nomenclature & Structure
- **State Segregation**: Maintains separate states for login payload versus the extended signup payload (which includes metadata like full name and DOB).
- **Tab Driven**: A single component handles both flows via the `isLogin` boolean state, dynamically revealing fields.

### 3. Dependencies & Imports
- **Routing**: `Navigate` to redirect already-authenticated users.
- **Store**: `useAuthStore` to access `login`, `signup`, and `user` state.
- **Icons**: `Mail`, `Lock`, `Loader2`, `User`, `Phone`, `Calendar`, `TrendingUp` from `lucide-react`.
- **Notifications**: `react-hot-toast` for user feedback.

### 4. Key Components / Functions / Classes

#### `LoginPage`
- **Purpose**: Render the authentication form and handle submission logic.
- **State**: `email`, `password`, `fullName`, `dob`, `contactInfo`, `confirmPassword`, `passwordMismatch`, `loading`.

#### `handleTabSwitch(toLogin)`
- **Purpose**: Resets the state of extended signup fields to prevent accidental submission of stale data when the user toggles between the Login and Sign Up tabs.

#### `handleSubmit(e)`
- **Purpose**: Intercepts the HTML form submission.
  - **Login Mode**: Validates presence of email/password, then calls `login()`.
  - **Signup Mode**: Validates all extended fields, explicitly checks that `password` strictly equals `confirmPassword`, then calls `signup()` passing the extended fields as user metadata.

### 5. Execution Flow / Logic
1. If a `user` object already exists in the auth store, the component immediately returns `<Navigate to="/backtests" />`.
2. The UI renders a heavily animated background using raw CSS injected via a `<style>` tag (keyframe animations `orb-drift`, `spin-ring-cw`).
3. Based on `isLogin`, the form conditionally renders extra fields (Name, DOB, Contact, Confirm Password).
4. The Date of Birth input features a custom `onChange` handler that automatically injects slashes (`/`) to enforce a `dd/mm/yyyy` format.
5. On submit, state validation is performed. If validation fails, `toast.error` fires or inline errors (like `passwordMismatch`) are triggered.
6. A successful async call to Supabase triggers the auth store update, causing a re-render that trips the `if (user)` redirect logic at the top of the component.
