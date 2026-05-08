---
title: "Workflow: Validate Knowledge"
description: "[已润色] Workflow: Validate Knowledge 的详细参考文档"
---

## Workflow: Validate Knowledge

## Workflow: Validate Knowledge

```javascript
async function validateKnowledge(tokenId, isGood) {
  const tx = await contract.validateKnowledge(tokenId, isGood);
  await tx.wait();
  console.log(`Validated token ${tokenId} as ${isGood ? 'positive' : 'negative'}`);
}
```
