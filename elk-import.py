import subprocess
import os
import json

# Configuration
target_elk = "http://127.0.0.1:10688"  # <-- replace with your actual target host
import_dir = "./elk_dump"
elasticdump_path = r"C:\Users\thulasi.reddy\AppData\Roaming\npm\elasticdump.cmd"

# Loop through exported settings files
for filename in os.listdir(import_dir):
    if filename.endswith("_settings.json"):
        index = filename.replace("_settings.json", "")
        print(f"Importing index: {index}")

        # Read and clean settings file (double-decode if needed)
        raw_path = os.path.join(import_dir, filename)
        with open(raw_path, "r") as f:
            content = f.read().strip()
            first_pass = json.loads(content)
            data = json.loads(first_pass) if isinstance(first_pass, str) else first_pass

        # Remove problematic keys
        for key in ["uuid", "version", "creation_date", "provided_name"]:
            data.get("settings", {}).get("index", {}).pop(key, None)

        cleaned_json = json.dumps(data)

        # Create index using cleaned settings
        subprocess.run([
            "curl", "-s", "-X", "PUT",
            f"{target_elk}/{index}",
            "-H", "Content-Type: application/json",
            "-d", cleaned_json
        ])

        # Apply mappings
        mapping_path = os.path.join(import_dir, f"{index}_mapping.json")
        subprocess.run([
            elasticdump_path,
            f"--input={mapping_path}",
            f"--output={target_elk}/{index}",
            "--type=mapping"
        ])
