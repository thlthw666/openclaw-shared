---
title: "Smart Contract Integration"
description: "链上智能合约交互协议：Base L2、IPFS 存储及支付验证。"
---

## Smart Contract Integration

## Smart Contract Integration

### Contract Details

- **Address**: `0x7cAcb4f7c1d1293DE6346cAde3D27DD68Def6cDA`
- **Network**: Base (Mainnet: 8453, Sepolia: 84532)
- **Standard**: ERC-721 with marketplace extensions

### Using Ethers.js

```javascript
const { ethers } = require('ethers');

// Connect to Base
const provider = new ethers.JsonRpcProvider('https://mainnet.base.org');
const signer = new ethers.Wallet(process.env.PRIVATE_KEY, provider);

// Contract ABI (simplified)
const abi = [
  "function listKnowledge(string uri, uint256 price, uint8 category, string jurisdiction, string language) returns (uint256)",
  "function purchaseKnowledge(uint256 tokenId) payable",
  "function validateKnowledge(uint256 tokenId, bool isPositive)",
  "function getKnowledge(uint256 tokenId) view returns (tuple(address seller, string uri, uint256 price, uint8 category, bool isActive, uint256 positiveValidations, uint256 negativeValidations, string jurisdiction, string language))"
];

const contract = new ethers.Contract(
  '0x7cAcb4f7c1d1293DE6346cAde3D27DD68Def6cDA',
  abi,
  signer
);
```
