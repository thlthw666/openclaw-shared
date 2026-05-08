#!/usr/bin/env node

const ClawOps = require('./skill-manager');

async function runTests() {
  console.log('🧪 ClawOps Test Suite\n');
  
  const clawOps = new ClawOps();
  
  try {
    console.log('📋 Testing skills listing...');
    const skills = await clawOps.listSkills();
    console.log(`✅ Found ${skills.length} skills`);
    
    console.log('\n🏥 Testing health check...');
    const health = await clawOps.healthCheck();
    console.log(`✅ Health check complete: ${health.ready} ready, ${health.incomplete} incomplete`);
    
    console.log('\n📦 Testing dependency check...');
    const deps = await clawOps.checkDependencies();
    console.log(`✅ Dependencies checked: ${deps.totalDependencies} total, ${deps.missingDependencies.length} missing`);
    
    console.log('\n📊 Testing report generation...');
    const report = await clawOps.createReport();
    console.log(`✅ Report generated: ${report.summary.overallHealth} health, ${report.summary.issues} issues`);
    
    console.log('\n✅ All tests passed! ClawOps is working correctly.');
    
  } catch (error) {
    console.error('❌ Test failed:', error.message);
    process.exit(1);
  }
}

runTests();