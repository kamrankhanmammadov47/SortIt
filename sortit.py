import os
import shutil
import json
from datetime import datetime

UNDO_LOG = "undo_log.json"
RULES_FILE = "rules.json"

EXTENSION_MAP = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Documents": [".pdf", ".docx", ".txt"],
    "Videos": [".mp4", ".mkv", ".avi"],
    "Audio": [".mp3", ".wav"],
    "Archives": [".zip", ".rar"]
}


def load_rules():
    if not os.path.exists(RULES_FILE):
        return []
    with open(RULES_FILE, "r") as f:
        return json.load(f)


def log_move(src, dst):
    entry = {
        "source": src,
        "destination": dst,
        "timestamp": datetime.now().isoformat()
    }

    data = []
    if os.path.exists(UNDO_LOG):
        with open(UNDO_LOG, "r") as f:
            data = json.load(f)

    data.append(entry)

    with open(UNDO_LOG, "w") as f:
        json.dump(data, f, indent=4)


def sort_folder(target_folder):
    rules = load_rules()

    for filename in os.listdir(target_folder):
        file_path = os.path.join(target_folder, filename)

        if os.path.isdir(file_path):
            continue

        moved = False
        for rule in rules:
            if rule["keyword"].lower() in filename.lower():
                dest_dir = os.path.join(target_folder, rule["destination"])
                os.makedirs(dest_dir, exist_ok=True)
                dest_path = os.path.join(dest_dir, filename)
                shutil.move(file_path, dest_path)
                log_move(dest_path, file_path)
                moved = True
                break

        if moved:
            continue

        _, ext = os.path.splitext(filename)
        for folder, extensions in EXTENSION_MAP.items():
            if ext.lower() in extensions:
                dest_dir = os.path.join(target_folder, folder)
                os.makedirs(dest_dir, exist_ok=True)
                dest_path = os.path.join(dest_dir, filename)
                shutil.move(file_path, dest_path)
                log_move(dest_path, file_path)
                break


def undo_last():
    if not os.path.exists(UNDO_LOG):
        print("Nothing to undo.")
        return

    with open(UNDO_LOG, "r") as f:
        data = json.load(f)

    if not data:
        print("Undo log is empty.")
        return

    last = data.pop()

    if os.path.exists(last["source"]):
        shutil.move(last["source"], last["destination"])

    with open(UNDO_LOG, "w") as f:
        json.dump(data, f, indent=4)

    print("Last action undone.")


if __name__ == "__main__":
    print("SortIt Utility")
    print("1. Sort folder")
    print("2. Undo last action")

    choice = input("Choose option: ")

    if choice == "1":
        path = input("Enter folder path: ")
        sort_folder(path)
        print("Sorting completed.")
    elif choice == "2":
        undo_last()
