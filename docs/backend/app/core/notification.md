# notification.py

## ELI5 Summary
This is the app's mailman. When a bot makes a trade or something important happens, this file knows how to log into a Gmail account and send you an email alert.

## Industry-Level Documentation

### 1. Overview
`app/core/notification.py` is a lightweight utility module responsible for dispatching outbound SMTP email notifications. It is primarily used to send trade execution alerts and system notifications to the user's registered email address.

### 2. Nomenclature & Structure
- **Synchronous Execution**: Currently utilizes the synchronous `smtplib` library. Future iterations may require an async wrapper (like `aiosmtplib`) if email volume increases to prevent blocking the event loop.

### 3. Dependencies & Imports
- **Standard Library**: `smtplib`, `email.message.EmailMessage`, `logging`.
- **Config**: Injects SMTP credentials dynamically from `app.core.config.settings`.

### 4. Key Components / Functions / Classes

#### `send_trade_email(user_email, subject, body)`
- **Purpose**: Constructs and sends a plaintext email.
- **Logic**:
  1. Instantiates an `EmailMessage` object and populates the `Subject`, `From`, `To`, and content.
  2. Opens a TLS-secured connection to the configured `SMTP_SERVER` (default Gmail).
  3. Authenticates using `SENDER_EMAIL` and `SENDER_PASSWORD`.
  4. Dispatches the message and logs the result.
- **Error Handling**: Wraps the network call in a broad `try/except` block. If the SMTP server rejects the connection (e.g., bad password), it logs the error but *does not* crash the caller, treating email delivery as a non-critical side effect.

### 5. Execution Flow / Logic
1. A service (e.g., the Live Trading bot manager) detects an order fill.
2. The service calls `send_trade_email(user.email, "Trade Executed", "Bought 1 BTC...")`.
3. The function synchronously connects to Google's SMTP servers, sends the packet, and closes the socket.
