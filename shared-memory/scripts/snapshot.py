import os
import json
import datetime

SNAPSHOT_DIR = "snapshots"

def save_snapshot(session_id, node_name, data):
    if not os.path.exists(SNAPSHOT_DIR):
        os.makedirs(SNAPSHOT_DIR)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{SNAPSHOT_DIR}/snap_{session_id}_{node_name}_{timestamp}.json"
    
    snapshot = {
        "node": node_name,
        "timestamp": timestamp,
        "session_id": session_id,
        "acquired_assets": data.get("assets", []),
        "failed_hypotheses": data.get("failures", []),
        "tactical_intent": data.get("intent", ""),
        "remaining_risks": data.get("risks", [])
    }
    
    with open(filename, "w") as f:
        json.dump(snapshot, f, indent=2)
    
    # Update latest pointer
    with open(f"{SNAPSHOT_DIR}/LATEST.json", "w") as f:
        json.dump(snapshot, f, indent=2)
        
    print(f"Snapshot saved: {filename}")

if __name__ == "__main__":
    # Example usage
    save_snapshot("main", "recon_node", {"assets": ["wechat-reader"], "intent": "Analyze CC leak article"})
