import subprocess
import requests
import os

# Configuration
source_elk = "http://127.0.0.1:10591"  # Replace with your actual source ELK host
export_dir = "./elk_dump"
elasticdump_path = r"C:\Users\thulasi.reddy\AppData\Roaming\npm\elasticdump.cmd"

# Create export directory
os.makedirs(export_dir, exist_ok=True)

# Get all non-system indices
response = requests.get(f"{source_elk}/_cat/indices?h=index")
indices = [line.strip() for line in response.text.splitlines() if not line.startswith(".")]

# Track success and failures
successful_indices = []
failed_indices = {}

for index in indices:
    print(f"Exporting index: {index}")
    success = True

    # Export mapping
    mapping_file = os.path.join(export_dir, f"{index}_mapping.json")
    result = subprocess.run([
        elasticdump_path,
        f"--input={source_elk}/{index}",
        f"--output={mapping_file}",
        "--type=mapping"
    ], capture_output=True, text=True)

    if result.returncode != 0:
        failed_indices[index] = f"Mapping export failed: {result.stderr.strip()}"
        success = False

    # Export settings
    if success:
        settings_file = os.path.join(export_dir, f"{index}_settings.json")
        result = subprocess.run([
            elasticdump_path,
            f"--input={source_elk}/{index}",
            f"--output={settings_file}",
            "--type=settings"
        ], capture_output=True, text=True)

        if result.returncode != 0:
            failed_indices[index] = f"Settings export failed: {result.stderr.strip()}"
            success = False

    if success:
        successful_indices.append(index)

# Summary
print("\n--- Summary ---")
print(f"Total indices found: {len(indices)}")
print(f"Successfully dumped indices: {len(successful_indices)}")
print(f"Failed indices: {len(failed_indices)}")

if failed_indices:
    print("\nFailed indices and reasons:")
    for idx, reason in failed_indices.items():
        print(f"- {idx}: {reason}")