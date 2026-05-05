# axiosClient.js

## ELI5 Summary
This is the messenger that talks to the backend server. Every time the app needs to fetch data or save settings, this file makes sure the request is securely packaged with your "access key". If the server complains (like if your session expired), this file automatically pops up an error message for you.

## Industry-Level Documentation

### 1. Overview
`axiosClient.js` configures the primary HTTP client used by the entire frontend application to communicate with the FastAPI backend. It utilizes Axios interceptors to automatically inject Supabase JWTs into the `Authorization` header and provides global, standardized error handling via toast notifications.

### 2. Nomenclature & Structure
- **Singleton Instance**: Exports a pre-configured `api` instance of Axios.
- **Interceptors**: Middleware functions that run immediately before a request is sent or immediately after a response is received.

### 3. Dependencies & Imports
- **Axios**: The underlying HTTP client.
- **Notifications**: `react-hot-toast` for global UI error feedback.
- **Auth**: `supabase` from `./supabaseClient` to fetch fresh tokens.

### 4. Key Components / Functions / Classes

#### `api.interceptors.request.use`
- **Purpose**: Asynchronous middleware that runs before every outgoing request. It calls `supabase.auth.getSession()` to guarantee that the absolute freshest JWT is attached to the `Authorization: Bearer <token>` header, preventing 401s from stale memory tokens.

#### `api.interceptors.response.use`
- **Purpose**: Middleware that catches all incoming responses.
  - **Success**: Passes the response through and logs it to the console for debugging.
  - **Error**: Parses the HTTP status code and backend error payload (`error.response.data.detail`).
    - **401**: Triggers a hard redirect (`window.location.href`) to the `/login` page.
    - **422**: Parses FastAPI/Pydantic validation errors and displays them via toast.
    - **429**: Handles rate-limit warnings.

### 5. Execution Flow / Logic
1. A component or API utility calls `axiosClient.get('/bots')`.
2. The Request Interceptor pauses the request, queries Supabase for the current session, injects the JWT, and resumes the request.
3. The server processes the request and responds.
4. The Response Interceptor catches the response. If it's a 200 OK, it returns the data to the caller.
5. If the server throws an error (e.g., 422 Unprocessable Entity), the interceptor catches it, formats the Pydantic error array into a readable string, triggers `toast.error()`, and then rejects the Promise so the calling function can handle its own local error states.
