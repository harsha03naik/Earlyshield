import os
import time
import random
import string

TEST_FOLDER = "C:/EARLYSHIELD_TEST"

def simulate_ransomware():
    # clean existing attacked files
    for existing in os.listdir(TEST_FOLDER):
        if existing.startswith("attacked_"):
            try:
                os.remove(os.path.join(TEST_FOLDER, existing))
            except:
                pass
    # create a burst of activity by writing and renaming many files
    for i in range(1, 80):  # 79 iterations to exceed write threshold
        fname = f"attacked_{i}.txt"
        file_path = os.path.join(TEST_FOLDER, fname)
        # ensure file exists
        with open(file_path, "w") as f:
            f.write("initial")
        # simulate encryption: overwrite with random data
        with open(file_path, "w") as f:
            f.write("".join(random.choices(string.ascii_letters + string.digits, k=100)))
        # simulate rename
        new_name = fname + ".locked"
        new_path = os.path.join(TEST_FOLDER, new_name)
        try:
            os.rename(file_path, new_path)
        except FileExistsError:
            os.remove(new_path)
            os.rename(file_path, new_path)
        time.sleep(0.05)  # faster bursts

    # also rename any existing files left over
    files = [f for f in os.listdir(TEST_FOLDER) if os.path.isfile(os.path.join(TEST_FOLDER, f))]
    for file in files:
        if not file.endswith(".locked"):
            file_path = os.path.join(TEST_FOLDER, file)
            with open(file_path, "w") as f:
                f.write("".join(random.choices(string.ascii_letters + string.digits, k=100)))
            new_name = file + ".locked"
            new_path = os.path.join(TEST_FOLDER, new_name)
            try:
                os.rename(file_path, new_path)
            except FileExistsError:
                os.remove(new_path)
                os.rename(file_path, new_path)
            time.sleep(0.5)  # additional bursts

if __name__ == "__main__":
    simulate_ransomware()