import os
import json
import subprocess

def get_installed_skills():
    # Attempt to list skills in common locations
    skill_dirs = ["/root/.openclaw/extensions/feishu-openclaw-plugin/skills"]
    skills = []
    for d in skill_dirs:
        if os.path.exists(d):
            skills.extend([os.path.join(d, s) for s in os.listdir(d)])
    return skills

def get_local_scripts():
    script_dir = "scripts"
    if os.path.exists(script_dir):
        return [os.path.join(script_dir, s) for s in os.listdir(script_dir)]
    return []

def recon():
    data = {
        "timestamp": str(subprocess.check_output(["date", "+%Y-%m-%d %H:%M:%S"]).decode().strip()),
        "skills": get_installed_skills(),
        "scripts": get_local_scripts(),
        "env_vars": [k for k in os.environ.keys() if "API" in k or "TOKEN" in k]
    }
    
    with open("ACTIVE-ASSETS.json", "w") as f:
        json.dump(data, f, indent=2)
    
    # Generate human readable for prompt injection
    with open("ACTIVE-ASSETS.md", "w") as f:
        f.write("# Active Assets Reconnaissance\n\n")
        f.write(f"Last Recon: {data['timestamp']}\n\n")
        f.write("## Available Skills\n")
        for s in data['skills']: f.write(f"- {s}\n")
        f.write("\n## Local Scripts\n")
        for s in data['scripts']: f.write(f"- {s}\n")
        
    print("Recon completed: ACTIVE-ASSETS.md generated.")

if __name__ == "__main__":
    recon()
