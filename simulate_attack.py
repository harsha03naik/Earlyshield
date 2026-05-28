import os
import time
import random
import string

# ---------------------------------------------------
# CONFIG
# ---------------------------------------------------

TEST_FOLDER = r"C:\EARLYSHIELD_TEST"

RANSOM_EXTENSIONS = [
    ".locked",
    ".encrypted",
    ".crypt",
    ".pay"
]

WRITE_DELAY = 0.1

# ---------------------------------------------------
# RANDOM DATA GENERATOR
# ---------------------------------------------------

def random_data(size=2048):

    return ''.join(

        random.choices(
            string.ascii_letters +
            string.digits,
            k=size
        )

    )


# ---------------------------------------------------
# SIMULATE ENCRYPTION
# ---------------------------------------------------

def simulate_encryption(filepath):

    try:

        # overwrite file with random data

        with open(filepath, "w") as f:

            f.write(random_data())

        # rename file with ransomware extension

        ext = random.choice(RANSOM_EXTENSIONS)

        new_path = filepath + ext

        os.rename(filepath, new_path)

        print(f"[ENCRYPTED] {new_path}")

    except Exception as e:

        print("Simulation error:", e)


# ---------------------------------------------------
# MASS FILE CREATION
# ---------------------------------------------------

def create_mass_files(count=20):

    for i in range(count):

        filename = f"victim_{i}.txt"

        path = os.path.join(TEST_FOLDER, filename)

        with open(path, "w") as f:

            f.write("Sensitive data\n")

    print(f"[+] Created {count} victim files")


# ---------------------------------------------------
# ATTACK SIMULATION
# ---------------------------------------------------

def launch_attack():

    print("\n===================================")
    print("EARLYSHIELD Ransomware Simulation")
    print("===================================\n")

    # ensure test folder exists

    os.makedirs(TEST_FOLDER, exist_ok=True)

    # create files

    create_mass_files()

    time.sleep(1)

    files = [

        os.path.join(TEST_FOLDER, f)

        for f in os.listdir(TEST_FOLDER)

        if os.path.isfile(
            os.path.join(TEST_FOLDER, f)
        )
    ]

    # simulate rapid encryption

    for filepath in files:

        simulate_encryption(filepath)

        time.sleep(WRITE_DELAY)

    print("\n[✓] Simulation completed")


# ---------------------------------------------------
# START
# ---------------------------------------------------

if __name__ == "__main__":

    launch_attack()