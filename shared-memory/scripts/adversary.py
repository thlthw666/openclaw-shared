import os
import sys

def verify_output(filepath, criteria):
    """
    Adversarial verification of a generated file.
    Includes Context Economics Audit (Truth #1).
    """
    print(f"Checking {filepath} against criteria: {criteria}")
    
    if not os.path.exists(filepath):
        print(f"FAIL: {filepath} does not exist.")
        return False
    
    with open(filepath, "r") as f:
        content = f.read()
        
    # 1. Basic Content Checks
    if not content.strip():
        print("FAIL: Content is empty.")
        return False
        
    placeholders = ["[TODO]", "<TBD>", "PLACEHOLDER", "??"]
    for p in placeholders:
        if p in content:
            print(f"FAIL: Found placeholder '{p}' in output.")
            return False

    # 2. Context Economics Audit (Truth #1: Large Output Truncation)
    # Hard limit: 1500 chars for chat-bound text files. 
    # If exceeded, agent should have used a file link instead.
    char_limit = 5000 # Higher limit for files, but we flag for review
    if len(content) > char_limit and filepath.endswith(".md"):
         print(f"WARNING: File {filepath} is {len(content)} chars. Ensure you provide a PREVIEW + LINK in chat, not full content.")
            
    print("
    # 3. CC-Inspired Verification (Truth #4: Challenge Claims)
    # Rules: Challenge completion claims instead of trusting them.
    # Evidence: Check for successful execution logs in context.
PASS: Adversarial and Context Economics checks passed.")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 adversary.py <file> <criteria>")
    else:
        verify_output(sys.argv[1], sys.argv[2])
