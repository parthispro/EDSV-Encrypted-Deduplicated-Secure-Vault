from pathlib import Path
import os
import hashlib
import json
from cryptography.fernet import Fernet, InvalidToken

VAULT = Path("Vault")
VAULT_FILES = VAULT / "files"
INDEX_FILE = VAULT / "index.json"
RESTORE_DIR = Path("Restored")
ENV_FILE = Path(".env")


def load_key():
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            if line.startswith("EDSV_KEY="):
                return line.split("=", 1)[1].strip().encode()

    key = Fernet.generate_key()
    with open(ENV_FILE, "a") as f:
        f.write("EDSV_KEY=" + key.decode() + "\n")
    return key


def get_file_hash(path):
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            sha.update(chunk)
    return sha.hexdigest()


def load_index():
    if INDEX_FILE.exists():
        try:
            return json.loads(INDEX_FILE.read_text())
        except (OSError, ValueError):
            print("index is damaged, making a new one")
    return {"files": {}}


def save_index(index):
    VAULT.mkdir(exist_ok=True)
    INDEX_FILE.write_text(json.dumps(index, indent=4))


def restore_vault(fernet, index):
    count = 0
    for rel_path, info in index["files"].items():
        encrypted_file = VAULT_FILES / (info["hash"] + ".enc")
        if not encrypted_file.exists():
            print("Missing vault file for", rel_path)
            continue

        try:
            data = fernet.decrypt(encrypted_file.read_bytes())
            out = RESTORE_DIR / rel_path
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            count += 1
            print("Restored :", out)
        except (OSError, InvalidToken):
            print("Error: Could not restore", rel_path)

    print("Restored", count, "files to", RESTORE_DIR)


print("----------------------------Welcome To EDSV-------------------------------\n")
print("----------------------plz follow the given procedure----------------------\n")

print("plz chose a option for Type : ")

while True:
    choice = input("0 for Folder , 1 for Specific file : ")

    if choice == "0":
        location = Path(input("Enter location of Folder : "))
        if location.is_dir():
            break
        else:
            print("plz enter a valid choice \n")

    elif choice == "1":
        location = Path(input("plz enter File path : "))

        if location.is_file():
            break
        else:
            print("plz enter a valid choice \n")

    else:
        print("plz enter a valid choice \n")

files = []

if choice == "0":
    for folder, subfolders, names in os.walk(location):
        subfolders[:] = [x for x in subfolders if not x.startswith(".")]
        for name in names:
            if name.startswith("."):
                print("skiping ", name)
                continue

            file_path = Path(folder) / name
            if file_path.is_symlink():
                print("skiping symlink ", name)
                continue

            try:
                if VAULT.resolve() in file_path.resolve().parents:
                    continue
            except OSError:
                continue

            print(name)
            files.append(file_path)

elif choice == "1":
    if location.name.startswith("."):
        print("skipping", location)

    elif location.is_symlink():
        print("invalid Format/Name : ", location.name)

    else:
        try:
            size = location.stat().st_size
            print(location.name, "----------------", size)
            files.append(location)

        except OSError:
            print("Error: Could not read file.")

if files:
    key = load_key()
    fernet = Fernet(key)
    index = load_index()

    VAULT.mkdir(exist_ok=True)
    VAULT_FILES.mkdir(exist_ok=True)

    stored = 0
    duplicates = 0
    failed = 0
    seen_hashes = []

    for file_path in files:
        try:
            rel_path = str(file_path.relative_to(location.parent))
        except ValueError:
            rel_path = file_path.name

        try:
            size = file_path.stat().st_size
            file_hash = get_file_hash(file_path)
        except OSError:
            print("Error: Could not read file:", file_path)
            failed += 1
            continue

        encrypted_file = VAULT_FILES / (file_hash + ".enc")

        if file_hash in seen_hashes or encrypted_file.exists():
            duplicates += 1
            print("Duplicate :", rel_path)
        else:
            try:
                data = file_path.read_bytes()
                encrypted_file.write_bytes(fernet.encrypt(data))
                seen_hashes.append(file_hash)
                stored += 1
                print("Encrypted :", rel_path, "----------------", size)
            except OSError:
                print("Error: Could not encrypt", rel_path)
                failed += 1
                continue

        index["files"][rel_path] = {"hash": file_hash, "size": size}

    save_index(index)

    print("\nEncrypted :", stored, " Duplicates :", duplicates, " Failed :", failed)

    answer = input("Do you want to restore the vault now ? (y/n) : ")
    if answer.lower() == "y":
        restore_vault(fernet, index)
