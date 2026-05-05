# events.py

## ELI5 Summary
This is a tiny formatting file. When the bot does something cool (like buying Bitcoin) and wants to tell the frontend, this file wraps that message in a special format that web browsers understand automatically without needing to refresh the page.

## Industry-Level Documentation

### 1. Overview
`app/modules/bots/events.py` provides utility functions for standardizing Server-Sent Events (SSE) payloads and routing them to the correct Redis pub/sub channels.

### 2. Nomenclature & Structure
- **SSE Format**: Server-Sent Events require a highly specific plaintext format: `data: <json_string>\n\n`. If the newlines are incorrect, the browser will ignore the packet.
- **Channel Routing**: Supports a unified interface for private user channels and global fallbacks.

### 3. Dependencies & Imports
- Native `json`.

### 4. Key Components / Functions / Classes

#### `channel_name(user_id)`
- Returns `channel:user_{user_id}:events` if a user ID is provided, otherwise falls back to `channel:global:events`. This ensures that sensitive trade execution logs are only pushed to the specific user's browser.

#### `make_event(event_type, message, bot_id, **extra)`
- **Purpose**: Serializes a Python dictionary into the strict SSE text format.
- **Payload Structure**:
  - `type`: Usually `SUCCESS`, `ERROR`, `HEARTBEAT`, or `CIRCUIT_BREAKER`.
  - `message`: Human-readable string for toast notifications.
  - `bot_id`: UUID of the bot, so the frontend knows which UI component to update.

#### `HEARTBEAT` (Constant)
- A pre-rendered `ping` event used to keep the HTTP stream alive through proxy servers (like Nginx or Cloudflare) which might otherwise sever idle connections.
