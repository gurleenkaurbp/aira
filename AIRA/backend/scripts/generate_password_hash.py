
from getpass import getpass
from pwdlib import PasswordHash


def main():
    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 12:
        print("Use a password with at least 12 characters.")
        return

    hashed_password = PasswordHash.recommended().hash(password)

    print("\nCopy this hash for the administrator SQL insert:\n")
    print(hashed_password)


if __name__ == "__main__":
    main()

# Password@12345