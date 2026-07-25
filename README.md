# Secure Local Password Manager

A modern, lightweight, and highly secure local password manager application built with Python 3, CustomTkinter, and SQLite3. Designed with a Model-View-Controller (MVC) architecture and Zero-Knowledge principles to ensure enterprise-grade data privacy and structured codebase management.

---

## Features

- **Enterprise-Grade Cryptography**
  - Key derivation via PBKDF2HMAC (SHA-256) utilizing a 16-byte cryptographically secure random salt.
  - Symmetric data encryption using AES-128 (Fernet).
  - Zero-Knowledge Architecture: neither raw passwords nor derived encryption keys are ever stored permanently on disk.
- **Multi-User Vault Isolation**
  - Complete data separation and privacy for multiple master accounts, securely isolated by unique user identifiers.
- **Full Credential CRUD**
  - Create, read, update (edit), and delete stored web or application credentials dynamically and securely.
- **Advanced Security Hardening**
  - Inactivity auto-logout: automatically locks the vault and purges active keys from memory after 10 minutes of user idle time.
  - Tiered login rate limiting: progressive lockout mechanism (5 to 30 minutes) triggered after consecutive failed attempts, to mitigate brute-force and dictionary attacks.
- **Modern Single-Window GUI**
  - Seamless view transitions inside a single application window without spawning external OS pop-ups.
  - Custom in-window modal overlay for clean and isolated credential editing.
  - Instant dark and light mode theme toggle via a segmented control interface.

---

## Architecture (MVC Pattern)

```text
password-manager/
├── app/
│   ├── controllers/    # Business logic, crypto engine, authentication, and rate limiting
│   ├── models/         # SQLite database schema, connections, and queries
│   ├── utils/          # Cryptography and hashing helper functions
│   └── views/          # CustomTkinter single-window GUI components and modal overlays
├── data/               # Local encrypted SQLite database directory (.db)
├── main.py             # Application entry point and global inactivity event listener
├── requirements.txt    # Project dependencies
└── README.md           # Project documentation
```

---

## Getting Started

### Prerequisites

- Python 3.10 or higher installed on your local system.

### Installation & Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   cd YOUR_REPO_NAME
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv venv
   ```

   On Windows:

   ```bash
   .\venv\Scripts\activate
   ```

   On macOS / Linux:

   ```bash
   source venv/bin/activate
   ```

3. **Install the required dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**

   ```bash
   python main.py
   ```

---

## Tech Stack

| Component     | Technology                        |
|---------------|------------------------------------|
| Language      | Python 3                          |
| GUI Framework | CustomTkinter                     |
| Database      | SQLite3                           |
| Cryptography  | Python `cryptography` library (Fernet, PBKDF2HMAC) |

---

## License

Distributed under the MIT License. See `LICENSE` for more information.
