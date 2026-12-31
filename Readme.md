# EDSV-Encrypted-Deduplicated-Secure-Vault

A simple command line vault that encrypts files and stores duplicate files only once.
A Simple Project to Learn File Handleing and Encryption in basic terms in python.

## How to run

```bash
python3 app.py
```

1. Choose `0` for a folder or `1` for a single file.
2. Enter the path.
3. Files are hashed with SHA-256. Duplicate files are not encrypted again.
4. Unique files are encrypted with Fernet and saved in `Vault/files/`.
5. `Vault/index.json` keeps the original file paths and hashes.
6. Choose `y` to decrypt and restore the files into `Restored/`.

The encryption key is created once and saved in `.env` (ignored by git). Keep this file safe, without it the vault cannot be decrypted.

Hidden files, hidden folders and symlinks are skipped.
