import os
import time

TEST_FOLDER = r"C:\EARLYSHIELD_TEST"

os.makedirs(TEST_FOLDER, exist_ok=True)

print("Simulating normal user activity...")

for i in range(15):

    filepath = os.path.join(
        TEST_FOLDER,
        f"normal_{i}.txt"
    )

    with open(filepath, "a") as f:

        f.write("Normal office work\n")

    print(f"Modified: {filepath}")

    time.sleep(2)

print("Normal activity completed.")