# security.py

## ELI5 Summary
This is the vault mechanism. When you paste your highly secret Binance API keys into the app, this file encrypts them into unreadable gibberish before saving them to the database. When the trading bots need to use them, this file decrypts them back into their original form.

## Industry-Level Documentation

### 1. Overview
`app/core/security.py` manages symmetric encryption and decryption for highly sensitive database fields (specifically, third-party Exchange API keys). It ensures that a database compromise does not leak plaintext trading credentials.

### 2. Nomenclature & Structure
- **Symmetric Encryption**: Uses Fernet (AES-128 in CBC mode with a SHA256 HMAC) from the `cryptography` package.
- **Singleton Cipher**: Instantiates the Fernet object once to prevent overhead.

### 3. Dependencies & Imports
- **Cryptography**: `Fernet` from `cryptography.fernet`.
- **Config**: Requires a base64-encoded 32-byte key defined in `settings.ENCRYPTION_KEY`.

### 4. Key Components / Functions / Classes

#### `_get_fernet()`
- **Purpose**: Internal lazy-loader for the Fernet cipher object. Raises a hard `ValueError` if `ENCRYPTION_KEY` is missing, as the application cannot safely operate on API keys without it.

#### `encrypt_api_key(plain_text: str) -> str`
- **Purpose**: Converts a plaintext string into a URL-safe base64-encoded encrypted string.

#### `decrypt_api_key(cipher_text: str) -> str`
- **Purpose**: Reverses the encryption, returning the plaintext key so the application can pass it to CCXT.

### 5. Execution Flow / Logic
1. The user submits a form saving their Binance keys.
2. The route handler calls `encrypt_api_key("real_secret_key")`.
3. The function returns `"gAAAAABk..."`, which is stored in the PostgreSQL database.
4. Hours later, a background task needs to check the user's balance.
5. It retrieves the row from the database and passes `"gAAAAABk..."` to `decrypt_api_key()`.
6. The function returns `"real_secret_key"`, which is passed to the Binance client.
