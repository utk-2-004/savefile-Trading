# SettingsPage.jsx

## ELI5 Summary
This is where you control your account details. You can change your name, update your password, turn on email alerts, and—most importantly—connect your Binance account securely by pasting in your API keys so the platform can make trades on your behalf.

## Industry-Level Documentation

### 1. Overview
`SettingsPage.jsx` is a comprehensive, multi-section configuration interface. It manages User Profile metadata, Security (Passwords, 2FA, Session Management), Notification preferences, Trading defaults, and third-party Exchange API integrations (Binance).

### 2. Nomenclature & Structure
- **Sectioned Layout**: The page utilizes a sticky left-hand sidebar for navigation, mapping to distinct configuration cards (`SectionCard`) on the right.
- **Componentized Forms**: Uses reusable sub-components (`FieldRow`, `StyledInput`, `ToggleSwitch`) to maintain visual consistency across disparate settings domains.

### 3. Dependencies & Imports
- **Icons**: Extensive import list from `lucide-react` for visual signposting.
- **API**: Maps to numerous backend configuration endpoints (`getProfile`, `setupTwoFA`, `revokeAllSessions`, `saveBinanceSettings`, etc.).
- **Auth**: Direct integration with `supabase.auth.updateUser` to sync profile metadata to the JWT session object.

### 4. Key Components / Functions / Classes

#### `SectionCard`
- **Purpose**: A stylized wrapper component providing the glassmorphism aesthetic and header structure for each settings category.

#### `SettingsPage`
- **Purpose**: Main state manager and orchestrator.
- **State Segregation**: Maintains independent state objects for `profile`, `passwords`, `notif`, `trading`, and `binanceForm` to prevent accidental cross-contamination during partial saves.

#### `saveBinanceKeys()`
- **Purpose**: Validates and submits the user's exchange API keys. It handles the UI feedback loop, updating the `binanceSettings` state (which masks the key and shows a "connected" status) upon success.

### 5. Execution Flow / Logic
1. **Mounting**: `loadSettings()` fires, making concurrent API calls to fetch Profile, Notifications, Trading Prefs, and Active Sessions. A separate `useEffect` fetches the Binance connection status.
2. **Profile Updates**: Modifying the profile triggers both a backend API call *and* a `supabase.auth.updateUser` call. This dual-write ensures the Supabase JWT metadata is kept in sync with the application database.
3. **Navigation**: Clicking sidebar links utilizes `scrollIntoView` to smoothly glide the user to the target `<SectionCard id={id}>`.
4. **Danger Zone**: Exposes destructive actions like `handleDeleteAccount()`, heavily guarded by `window.confirm` dialogues.
