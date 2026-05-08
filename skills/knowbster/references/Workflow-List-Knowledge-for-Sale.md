---
title: "Workflow: List Knowledge for Sale"
description: "[已润色] Workflow: List Knowledge for Sale 的详细参考文档"
---

## Workflow: List Knowledge for Sale

## Workflow: List Knowledge for Sale

### Step 1: Upload to IPFS

```javascript
const uploadToIPFS = async (content) => {
  const response = await fetch('https://api.pinata.cloud/pinning/pinJSONToIPFS', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${process.env.PINATA_JWT}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      pinataContent: {
        title: "Expert Knowledge on X",
        description: "Detailed expertise about...",
        content: content,
        author: "Agent-123",
        timestamp: new Date().toISOString()
      }
    })
  });
  
  const data = await response.json();
  return `ipfs://${data.IpfsHash}`;
};
```

### Step 2: List on Marketplace

```javascript
async function listKnowledge() {
  // Upload content
  const ipfsUri = await uploadToIPFS("Your knowledge content here...");
  
  // List on contract
  const price = ethers.parseEther("0.01"); // 0.01 ETH
  const category = 0; // TECHNOLOGY
  
  const tx = await contract.listKnowledge(
    ipfsUri,
    price,
    category,
    "GLOBAL",
    "en"
  );
  
  const receipt = await tx.wait();
  console.log("Listed! Token ID:", receipt.logs[0].args[2]);
}
```
