import os
import json
import yaml
import shutil

# Define paths
HEADER = """# ============================================================
# George Washington University - DC08
# Course     : CSCI8405 - Cybersecurity Architectures
# Description: Final result from hardening process
# Author     : Joshsua J. Gonzalez
# ============================================================\n\n"""

TEXT_FILE_EXTENSIONS = {'.py', '.yml', '.yaml', '.json', '.Dockerfile', '', '.txt', '.sh', '.env', '.conf', '.cfg', '.md', '.html', '.js', '.ts', '.rb', '.go', '.pl', '.ini'}
SOURCE_DIR = '../before'
SOURCE_SEC = '../hardened'
TARGET_DIR = '../systemhardened'

def copy_project_structure():
    print(f"[*] Copying project from {SOURCE_DIR} to {TARGET_DIR}")
    if os.path.exists(TARGET_DIR):
        shutil.rmtree(TARGET_DIR)
    shutil.copytree(SOURCE_DIR, TARGET_DIR)
    print("[+] Project copied successfully.")

def harden_daemon_json(path):
    print(f"[*] Hardening Docker daemon config: {path}")
    config = {
        "no-new-privileges": True,
        "icc": False,
        "live-restore": True
    }
    try:
        if os.path.exists(path):
            with open(path, 'r') as f:
                existing = json.load(f)
        else:
            existing = {}
        existing.update(config)
        with open(path, 'w') as f:
            json.dump(existing, f, indent=4)
        print("[+] daemon.json updated.")
    except Exception as e:
        print(f"[!] Failed to update daemon.json: {e}")

def harden_dockerfile(path):
    print(f"[*] Hardening Dockerfile: {path}")
    if not os.path.exists(path):
        print("[!] Dockerfile not found.")
        return

    with open(path, 'r') as f:
        lines = f.readlines()

    updated_lines = []
    has_user = any("USER " in l for l in lines)
    has_healthcheck = any("HEALTHCHECK" in l for l in lines)

    for line in lines:
        if 'FROM' in line and ':3.9-alpine' in line:
            line = line.replace(':3.9-alpine', ':3.13-alpine')
        updated_lines.append(line)

    if not has_user:
        updated_lines.append('\n# Add non-root user\nUSER appuser\n')
    if not has_healthcheck:
        updated_lines.append('\n# Add container health check\nHEALTHCHECK CMD curl --fail http://localhost:5000/ || exit 1\n')

    with open(path, 'w') as f:
        f.writelines(updated_lines)
    print("[+] Dockerfile hardened.")

def harden_compose(path):
    print(f"[*] Hardening docker-compose.yml: {path}")
    if not os.path.exists(path):
        print("[!] docker-compose.yml not found.")
        return

    with open(path, 'r') as f:
        data = yaml.safe_load(f)

    for name, service in data.get('services', {}).items():
        service.setdefault('read_only', True)
        service.setdefault('mem_limit', '256m')
        service.setdefault('pids_limit', 100)
        if 'security_opt' not in service:
            service['security_opt'] = ['no-new-privileges:true']

    with open(path, 'w') as f:
        yaml.dump(data, f, sort_keys=False)
    print("[+] docker-compose.yml hardened.")

def harden_makefile(path):
    print(f"[*] Hardening Makefile: {path}")
    if not os.path.exists(path):
        print("[!] Makefile not found.")
        return

    try:
        with open(path, 'r') as f:
            lines = f.readlines()

        updated_lines = [line.replace('3.9-alpine', '3.13-alpine') for line in lines]

        with open(path, 'w') as f:
            f.writelines(updated_lines)

        print("[+] Makefile hardened: image version updated to 3.13-slim.")
    except Exception as e:
        print(f"[!] Failed to harden Makefile: {e}")

def securing_from_source_sec():
    print(f"[*] Securing files in {TARGET_DIR} with files from {SOURCE_SEC}")
    for root, dirs, files in os.walk(SOURCE_SEC):
        rel_path = os.path.relpath(root, SOURCE_SEC)
        dest_path = os.path.join(TARGET_DIR, rel_path)
        os.makedirs(dest_path, exist_ok=True)
        for file in files:
            src_file = os.path.join(root, file)
            dst_file = os.path.join(dest_path, file)
            shutil.copy2(src_file, dst_file)
            print(f"[+] Securing: {dst_file}")
    print("[✔] Hardening Process complete.")

def prepend_header_to_files():
    #print("[*] Adding header to all applicable files in target directory...")
    
    for root, dirs, files in os.walk(TARGET_DIR):
        for file in files:
            file_path = os.path.join(root, file)
            _, ext = os.path.splitext(file_path)

            # Check for supported extensions or specific known text files
            if ext in TEXT_FILE_EXTENSIONS or 'Dockerfile' in file:
                try:
                    with open(file_path, 'r') as original:
                        content = original.read()

                    with open(file_path, 'w') as modified:
                        modified.write(HEADER + content)
                    
                    #print(f"[+] Header added to: {file_path}")
                except Exception as e:
                    print(f"[!] Failed to add header to {file_path}: {e}")

   # print("[✔] Header injection completed.")


if __name__ == "__main__":
    print("[*] Starting hardening process...")
    copy_project_structure()

    harden_daemon_json(os.path.join(TARGET_DIR, 'daemon.json'))
    harden_dockerfile(os.path.join(TARGET_DIR, 'Dockerfile'))
    harden_compose(os.path.join(TARGET_DIR, 'docker-compose.yml'))
    harden_makefile(os.path.join(TARGET_DIR, 'Makefile'))
    securing_from_source_sec()
    prepend_header_to_files()


    print("[✔] System hardening complete.")
