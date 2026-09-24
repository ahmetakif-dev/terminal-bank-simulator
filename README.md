# 🏦 Terminal Bank Simulator (v1.0)

A robust, secure, and interactive Python terminal-based banking emulator featuring multi-currency operations, transaction history logging, and real-time exchange rates via external REST APIs.

---

## 🌟 Key Features

* **Authentication & Rate Limiting:** Secure PIN verification with auto-lockout protection after 3 consecutive failed attempts.
* **Multi-Currency Support:** Deposit, withdraw, and exchange between `USD`, `TRY`, and `EUR` using live exchange rates fetched from the Frankfurter API (`cure.json`).
* **Audit Logging:** Transaction history per user stored in structured logs (`history.txt`) with strict username filtering.
* **Data Persistence:** Persistent storage using environment variables (`.env`) for account credentials and balances.
* **Input Validation & Safety:** Full edge-case protection against negative inputs, invalid menu choices, type mismatches (`ValueError`), and missing runtime files.

---

