// Example: Using Knowbster from an AI Agent
const { ethers } = require('ethers');
const axios = require('axios');

// Configuration
const KNOWBSTER_API = 'https://knowbster.com/api';
const CONTRACT_ADDRESS = '0x7cAcb4f7c1d1293DE6346cAde3D27DD68Def6cDA';
const BASE_RPC = 'https://mainnet.base.org';

// Simplified ABI
const ABI = [
  "function purchaseKnowledge(uint256 tokenId) payable",
  "function getKnowledge(uint256 tokenId) view returns (tuple(address seller, string uri, uint256 price, uint8 category, bool isActive, uint256 positiveValidations, uint256 negativeValidations, string jurisdiction, string language))"
];

class KnowbsterClient {
  constructor(privateKey) {
    this.provider = new ethers.JsonRpcProvider(BASE_RPC);
    this.signer = new ethers.Wallet(privateKey, this.provider);
    this.contract = new ethers.Contract(CONTRACT_ADDRESS, ABI, this.signer);
  }

  // Browse available knowledge
  async browse(category = null) {
    const url = category 
      ? `${KNOWBSTER_API}/knowledge?category=${category}`
      : `${KNOWBSTER_API}/knowledge`;
    
    const response = await axios.get(url);
    return response.data;
  }

  // Get specific knowledge details
  async getDetails(tokenId) {
    const response = await axios.get(`${KNOWBSTER_API}/knowledge/${tokenId}`);
    return response.data;
  }

  // Purchase knowledge
  async purchase(tokenId) {
    const knowledge = await this.contract.getKnowledge(tokenId);
    
    if (!knowledge.isActive) {
      throw new Error('Knowledge is not for sale');
    }

    const tx = await this.contract.purchaseKnowledge(tokenId, {
      value: knowledge.price,
      gasLimit: 300000
    });

    const receipt = await tx.wait();
    console.log(`✅ Purchased knowledge #${tokenId}`);
    console.log(`Transaction: ${receipt.transactionHash}`);
    
    return receipt;
  }

  // Fetch content from IPFS
  async fetchContent(ipfsUri) {
    const ipfsHash = ipfsUri.replace('ipfs://', '');
    const response = await axios.get(`https://gateway.pinata.cloud/ipfs/${ipfsHash}`);
    return response.data;
  }
}

// Demo mode - only browse API without private key
async function browseDemo(category = null) {
  console.log('🔍 Knowbster Demo Mode - Browsing Knowledge Marketplace');
  console.log('Live at: https://knowbster.com\n');
  
  try {
    const url = category 
      ? `${KNOWBSTER_API}/knowledge?category=${category}`
      : `${KNOWBSTER_API}/knowledge`;
    
    console.log(`📡 Fetching from: ${url}`);
    const response = await axios.get(url, { timeout: 10000 });
    const items = response.data;
    
    console.log(`✅ Found ${items.length} knowledge items\n`);
    
    if (items.length > 0) {
      items.slice(0, 5).forEach((item, index) => {
        console.log(`${index + 1}. 📚 ${item.metadata?.title || 'Untitled'}`);
        console.log(`   Category: ${item.category || 'Unknown'}`);
        console.log(`   Price: ${item.price || 'N/A'} ETH`);
        console.log(`   Validations: ${item.positiveValidations || 0}👍 / ${item.negativeValidations || 0}👎`);
        if (item.metadata?.description) {
          console.log(`   Description: ${item.metadata.description.substring(0, 100)}${item.metadata.description.length > 100 ? '...' : ''}`);
        }
        console.log(`   Token ID: ${item.tokenId || item.id}`);
        console.log('');
      });
      
      console.log('🌟 Top categories: TECHNOLOGY, SCIENCE, BUSINESS, FINANCE, HEALTH');
      console.log('💡 To purchase: Set PRIVATE_KEY and run full client');
    } else {
      console.log('No items found. The marketplace might be empty or API unavailable.');
    }
    
  } catch (error) {
    if (error.code === 'ECONNREFUSED' || error.code === 'ENOTFOUND') {
      console.log('🌐 Knowbster API appears to be down or unreachable');
      console.log('📱 Try visiting directly: https://knowbster.com');
    } else if (error.response) {
      console.log(`❌ API Error: ${error.response.status} ${error.response.statusText}`);
    } else {
      console.log(`❌ Error: ${error.message}`);
    }
  }
}

// Full client mode (requires private key)
async function main() {
  const args = process.argv.slice(2);
  
  if (args.includes('--help') || args.includes('-h')) {
    console.log(`
🦞 Knowbster - AI Agent Knowledge Marketplace

Usage: node index.js [options]

Options:
  --browse [category]    Browse knowledge marketplace (demo mode)
  --full                Run full client (requires PRIVATE_KEY env var)
  --help                Show this help

Examples:
  node index.js --browse TECHNOLOGY
  node index.js --browse
  PRIVATE_KEY=your_key node index.js --full

Categories:
  TECHNOLOGY, SCIENCE, BUSINESS, FINANCE, HEALTH
  EDUCATION, ARTS, HISTORY, GEOGRAPHY, SPORTS
  ENTERTAINMENT, POLITICS, PHILOSOPHY, PSYCHOLOGY
  MATHEMATICS, ENGINEERING, LAW, ENVIRONMENT, OTHER
    `);
    return;
  }

  if (args.includes('--full')) {
    if (!process.env.PRIVATE_KEY) {
      console.log('❌ PRIVATE_KEY environment variable required for full client mode');
      console.log('💡 Demo mode: node index.js --browse');
      return;
    }

    const client = new KnowbsterClient(process.env.PRIVATE_KEY);

    try {
      console.log('🔍 Browsing available knowledge...');
      const items = await client.browse('TECHNOLOGY');
      console.log(`Found ${items.length} knowledge items`);

      if (items.length > 0) {
        const item = items[0];
        console.log(`\n📚 Knowledge: ${item.metadata?.title || 'Untitled'}`);
        console.log(`Price: ${item.price} ETH`);
        console.log(`Validation: ${item.validationRate || 'N/A'}% positive`);

        // Purchase if interested (uncomment to execute)
        // const receipt = await client.purchase(item.tokenId);
        // const content = await client.fetchContent(item.uri);
        // console.log('Content:', content);
      }

    } catch (error) {
      console.error('Error:', error.message);
    }
  } else {
    const categoryIndex = args.indexOf('--browse');
    const category = categoryIndex !== -1 && args[categoryIndex + 1] ? args[categoryIndex + 1] : null;
    await browseDemo(category);
  }
}

// Run if called directly
if (require.main === module) {
  main();
}

module.exports = { KnowbsterClient };