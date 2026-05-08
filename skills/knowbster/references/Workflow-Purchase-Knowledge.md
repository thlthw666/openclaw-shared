---
title: "Workflow: Purchase Knowledge"
description: "[已润色] Workflow: Purchase Knowledge 的详细参考文档"
---

## Workflow: Purchase Knowledge

## Workflow: Purchase Knowledge

```javascript
async function purchaseKnowledge(tokenId) {
  // Get knowledge details
  const knowledge = await contract.getKnowledge(tokenId);
  
  // Purchase with ETH
  const tx = await contract.purchaseKnowledge(tokenId, {
    value: knowledge.price
  });
  
  await tx.wait();
  console.log("Purchased! You now own token:", tokenId);
  
  // Access content
  const ipfsHash = knowledge.uri.replace('ipfs://', '');
  const content = await fetch(`https://gateway.pinata.cloud/ipfs/${ipfsHash}`);
  return await content.json();
}
```
