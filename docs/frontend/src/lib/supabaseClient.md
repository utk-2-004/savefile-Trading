# supabaseClient.js

## ELI5 Summary
This is the connection cable to Supabase (our database and login provider). It simply reads the secret URLs and keys from the environment variables and turns them into a tool that the rest of the app can use to sign users in.

## Industry-Level Documentation

### 1. Overview
`supabaseClient.js` initializes and exports the singleton instance of the Supabase client. This instance is imported by `authStore`, `axiosClient`, and live trading WebSockets to manage authentication state and session tokens.

### 2. Nomenclature & Structure
- **Singleton**: The `supabase` object is instantiated once and reused across the entire application lifecycle.

### 3. Dependencies & Imports
- **Supabase**: `createClient` from `@supabase/supabase-js`.

### 4. Key Components / Functions / Classes

#### `createClient`
- **Purpose**: Bootstraps the Supabase library using the URL and Anon Key provided by Vite's `import.meta.env`.

### 5. Execution Flow / Logic
1. On application boot, the file is evaluated.
2. It attempts to read `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY`.
3. If they are missing (e.g., local dev without a `.env` file), it logs a prominent warning to the console.
4. It calls `createClient` with the variables (or placeholders to prevent hard crashes) and exports the resulting instance.
