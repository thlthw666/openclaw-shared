#!/usr/bin/env node

const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

class ClawOps {
  constructor() {
    this.workspaceDir = '/home/node/.openclaw/workspace';
    this.skillsDir = path.join(this.workspaceDir, 'skills');
  }

  async listSkills() {
    const skills = [];
    try {
      const entries = fs.readdirSync(this.skillsDir, { withFileTypes: true });
      
      for (const entry of entries) {
        if (entry.isDirectory()) {
          const skillPath = path.join(this.skillsDir, entry.name);
          const skillData = await this.analyzeSkill(skillPath, entry.name);
          skills.push(skillData);
        }
      }
    } catch (error) {
      console.error('Error reading skills directory:', error.message);
    }
    
    return skills;
  }

  async analyzeSkill(skillPath, skillName) {
    const skillData = {
      name: skillName,
      path: skillPath,
      hasPackageJson: false,
      hasSkillMd: false,
      status: 'unknown',
      dependencies: [],
      scripts: []
    };

    try {
      // Check for package.json
      const packageJsonPath = path.join(skillPath, 'package.json');
      if (fs.existsSync(packageJsonPath)) {
        skillData.hasPackageJson = true;
        const packageJson = JSON.parse(fs.readFileSync(packageJsonPath, 'utf8'));
        skillData.version = packageJson.version || '1.0.0';
        skillData.dependencies = Object.keys(packageJson.dependencies || {});
        skillData.scripts = Object.keys(packageJson.scripts || {});
      }

      // Check for SKILL.md
      const skillMdPath = path.join(skillPath, 'SKILL.md');
      if (fs.existsSync(skillMdPath)) {
        skillData.hasSkillMd = true;
        const skillContent = fs.readFileSync(skillMdPath, 'utf8');
        const nameMatch = skillContent.match(/name:\s*(.+)/);
        const descMatch = skillContent.match(/description:\s*(.+)/);
        
        if (nameMatch) skillData.displayName = nameMatch[1].trim();
        if (descMatch) skillData.description = descMatch[1].trim();
      }

      // Determine status
      if (skillData.hasPackageJson && skillData.hasSkillMd) {
        skillData.status = 'ready';
      } else if (skillData.hasSkillMd) {
        skillData.status = 'basic';
      } else {
        skillData.status = 'incomplete';
      }
    } catch (error) {
      skillData.status = 'error';
      skillData.error = error.message;
    }

    return skillData;
  }

  async healthCheck() {
    const skills = await this.listSkills();
    const report = {
      total: skills.length,
      ready: 0,
      basic: 0,
      incomplete: 0,
      error: 0,
      timestamp: new Date().toISOString()
    };

    const details = [];

    for (const skill of skills) {
      report[skill.status]++;
      details.push(skill);
    }

    return { ...report, skills: details };
  }

  async checkDependencies() {
    const skills = await this.listSkills();
    const allDeps = new Set();
    const depUsage = {};

    for (const skill of skills) {
      for (const dep of skill.dependencies) {
        allDeps.add(dep);
        if (!depUsage[dep]) {
          depUsage[dep] = [];
        }
        depUsage[dep].push(skill.name);
      }
    }

    // Check if dependencies are available
    const missingDeps = [];
    for (const dep of allDeps) {
      try {
        require.resolve(dep);
      } catch (e) {
        missingDeps.push({
          dependency: dep,
          usedBy: depUsage[dep]
        });
      }
    }

    return {
      totalDependencies: allDeps.size,
      missingDependencies: missingDeps,
      usage: depUsage
    };
  }

  async createReport() {
    const health = await this.healthCheck();
    const dependencies = await this.checkDependencies();

    return {
      health,
      dependencies,
      generated: new Date().toISOString(),
      summary: {
        overallHealth: health.ready > 0 ? 'good' : 'warning',
        issues: health.incomplete + health.error + dependencies.missingDependencies.length
      }
    };
  }
}

// CLI Interface
async function main() {
  const args = process.argv.slice(2);
  const clawOps = new ClawOps();

  if (args.includes('--help') || args.includes('-h')) {
    console.log(`
ClawOps - OpenClaw Skill Orchestration Tool

Usage: node skill-manager.js [options]

Options:
  --list, -l           List all installed skills
  --health, -H         Perform health check
  --report, -r         Generate comprehensive report
  --deps, -d           Check dependencies
  --help, -h           Show this help message

Examples:
  node skill-manager.js --list
  node skill-manager.js --health
  node skill-manager.js --report
    `);
    return;
  }

  if (args.includes('--list') || args.includes('-l')) {
    console.log('📋 Installed Skills:');
    const skills = await clawOps.listSkills();
    
    if (skills.length === 0) {
      console.log('  No skills found.');
      return;
    }

    for (const skill of skills) {
      const statusIcon = {
        ready: '🟢',
        basic: '🟡',
        incomplete: '🟠',
        error: '🔴',
        unknown: '⚪'
      }[skill.status];

      console.log(`  ${statusIcon} ${skill.name} (${skill.status})`);
      if (skill.displayName) console.log(`      Display: ${skill.displayName}`);
      if (skill.description) console.log(`      Description: ${skill.description.substring(0, 80)}${skill.description.length > 80 ? '...' : ''}`);
      if (skill.version) console.log(`      Version: ${skill.version}`);
      if (skill.dependencies.length > 0) console.log(`      Dependencies: ${skill.dependencies.join(', ')}`);
      console.log('');
    }
    return;
  }

  if (args.includes('--health') || args.includes('-H')) {
    console.log('🏥 Skills Health Report:');
    const health = await clawOps.healthCheck();
    
    console.log(`  Total Skills: ${health.total}`);
    console.log(`  🟢 Ready: ${health.ready}`);
    console.log(`  🟡 Basic: ${health.basic}`);
    console.log(`  🟠 Incomplete: ${health.incomplete}`);
    console.log(`  🔴 Error: ${health.error}`);
    console.log(`  Generated: ${health.timestamp}`);
    
    if (health.error > 0 || health.incomplete > 0) {
      console.log('\n⚠️  Issues found:');
      health.skills.filter(s => s.status === 'error' || s.status === 'incomplete').forEach(skill => {
        console.log(`  • ${skill.name}: ${skill.status}`);
        if (skill.error) console.log(`    Error: ${skill.error}`);
      });
    }
    return;
  }

  if (args.includes('--deps') || args.includes('-d')) {
    console.log('📦 Dependencies Check:');
    const deps = await clawOps.checkDependencies();
    
    console.log(`  Total Dependencies: ${deps.totalDependencies}`);
    console.log(`  Missing Dependencies: ${deps.missingDependencies.length}`);
    
    if (deps.missingDependencies.length > 0) {
      console.log('\n❌ Missing Dependencies:');
      deps.missingDependencies.forEach(dep => {
        console.log(`  • ${dep.dependency} (used by: ${dep.usedBy.join(', ')})`);
      });
    } else {
      console.log('  ✅ All dependencies are available');
    }
    return;
  }

  if (args.includes('--report') || args.includes('-r')) {
    console.log('📊 Comprehensive Report:');
    const report = await clawOps.createReport();
    
    console.log(`\n🏥 Health Summary:`);
    console.log(`  Overall: ${report.summary.overallHealth}`);
    console.log(`  Total Issues: ${report.summary.issues}`);
    
    console.log(`\n📊 Health Details:`);
    console.log(`  Ready: ${report.health.ready}`);
    console.log(`  Basic: ${report.health.basic}`);
    console.log(`  Incomplete: ${report.health.incomplete}`);
    console.log(`  Error: ${report.health.error}`);
    
    console.log(`\n📦 Dependencies:`);
    console.log(`  Total: ${report.dependencies.totalDependencies}`);
    console.log(`  Missing: ${report.dependencies.missingDependencies.length}`);
    
    console.log(`\n🕐 Generated: ${report.generated}`);
    return;
  }

  // Default: show basic status
  console.log('🤖 ClawOps - OpenClaw Skills Manager');
  console.log('Use --help for usage options');
  
  const health = await clawOps.healthCheck();
  console.log(`\n📊 Quick Status: ${health.ready} ready, ${health.incomplete} incomplete, ${health.error} errors`);
}

if (require.main === module) {
  main().catch(console.error);
}

module.exports = ClawOps;