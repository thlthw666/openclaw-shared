/**
 * Awesome OpenClaw Skills Manager
 * 一个全面的 OpenClaw 技能管理和发现工具
 */

const { execSync } = require('child_process');
const { readFileSync, writeFileSync, existsSync } = require('fs');
const { join } = require('path');

// 获取用户主目录
const homedir = () => '/home/node';
const CONFIG_FILE = join(homedir(), '.openclaw', 'awesome-skills.json');
const SKILLS_DIR = '/home/node/.openclaw/workspace/skills';
const CLAWHUB_BIN = join(homedir(), '.npm-global', 'bin', 'clawhub');

// 默认配置
const DEFAULT_CONFIG = {
  registry: "https://clawhub.com",
  skills_dir: SKILLS_DIR,
  auto_update: true,
  categories: {
    network: ["bird", "discord", "slack", "telegram", "feishu"],
    productivity: ["notion", "obsidian", "trello", "apple-notes"],
    entertainment: ["spotify-player", "sonoscli", "sag"],
    development: ["github", "coding-agent", "skill-creator"],
    "smart-home": ["openhue", "things-mac"],
    utilities: ["weather", "summary", "gifgrep", "model-usage"]
  },
  featured: {
    hot: ["bird", "notion", "coding-agent", "weather", "github"],
    beginner: ["weather", "summary", "gifgrep", "session-logs", "model-usage"],
    advanced: ["coding-agent", "clawbridge", "autonomous-brain", "healthcheck"]
  }
};

// 技能分类
const SKILL_CATEGORIES = {
  "🌐 网络与通信": "network",
  "📄 文档与笔记": "productivity", 
  "🎵 娱乐与媒体": "entertainment",
  "🔧 开发与工具": "development",
  "🏠 智能家居": "smart-home",
  "🔧 实用工具": "utilities"
};

class AwesomeSkillsManager {
  constructor() {
    this.config = this.loadConfig();
  }

  loadConfig() {
    if (existsSync(CONFIG_FILE)) {
      try {
        return JSON.parse(readFileSync(CONFIG_FILE, 'utf8'));
      } catch (error) {
        console.warn('配置文件解析失败，使用默认配置:', error.message);
      }
    }
    return DEFAULT_CONFIG;
  }

  saveConfig() {
    try {
      writeFileSync(CONFIG_FILE, JSON.stringify(this.config, null, 2));
    } catch (error) {
      console.error('保存配置失败:', error.message);
    }
  }

  executeClawHub(command) {
    try {
      const env = { ...process.env, PATH: `${process.env.PATH}:${join(homedir(), '.npm-global', 'bin')}` };
      const result = execSync(`${CLAWHUB_BIN} ${command}`, { 
        encoding: 'utf8', 
        env,
        timeout: 30000 
      });
      return result;
    } catch (error) {
      console.error('ClawHub 命令执行失败:', error.message);
      return null;
    }
  }

  searchSkills(query, options = {}) {
    console.log(`🔍 搜索技能: "${query}"`);
    
    let command = `search "${query}"`;
    if (options.category) {
      command += ` --category ${options.category}`;
    }
    if (options.topRated) {
      command += ' --top-rated';
    }
    
    const result = this.executeClawHub(command);
    if (result) {
      console.log(result);
    }
  }

  listSkills(options = {}) {
    console.log('📋 技能列表');
    
    let command = 'list';
    if (options.installed) {
      command += ' --installed';
    }
    
    const result = this.executeClawHub(command);
    if (result) {
      console.log(result);
      this.displayCategories();
    }
  }

  installSkill(skillName, version = null) {
    console.log(`📦 安装技能: ${skillName}`);
    
    let command = `install ${skillName}`;
    if (version) {
      command += ` --version ${version}`;
    }
    
    const result = this.executeClawHub(command);
    if (result && result.includes('✔')) {
      console.log(`✅ ${skillName} 安装成功!`);
    } else {
      console.log(`❌ ${skillName} 安装失败`);
    }
  }

  updateSkill(skillName, options = {}) {
    console.log(`🔄 更新技能: ${skillName}`);
    
    let command = `update ${skillName}`;
    if (options.version) {
      command += ` --version ${options.version}`;
    }
    if (options.force) {
      command += ' --force';
    }
    
    const result = this.executeClawHub(command);
    if (result) {
      console.log(result);
    }
  }

  updateAllSkills() {
    console.log('🔄 更新所有技能');
    const result = this.executeClawHub('update --all');
    if (result) {
      console.log(result);
    }
  }

  uninstallSkill(skillName) {
    console.log(`🗑️ 卸载技能: ${skillName}`);
    
    // 这里需要实现技能卸载逻辑
    // 通常是删除技能目录和更新配置
    const skillPath = join(SKILLS_DIR, skillName);
    
    try {
      if (existsSync(skillPath)) {
        execSync(`rm -rf ${skillPath}`);
        console.log(`✅ ${skillName} 卸载成功`);
      } else {
        console.log(`❌ ${skillName} 未找到`);
      }
    } catch (error) {
      console.error(`❌ ${skillName} 卸载失败:`, error.message);
    }
  }

  displayCategories() {
    console.log('\n📚 技能分类:');
    Object.entries(SKILL_CATEGORIES).forEach(([emoji, category]) => {
      console.log(`  ${emoji} ${category}`);
    });
  }

  displayFeaturedSkills() {
    console.log('\n⭐ 推荐技能:');
    
    console.log('🔥 热门技能:');
    this.config.featured.hot.forEach(skill => {
      console.log(`  • ${skill}`);
    });
    
    console.log('\n👶 适合新手:');
    this.config.featured.beginner.forEach(skill => {
      console.log(`  • ${skill}`);
    });
    
    console.log('\n⚡ 高级用户:');
    this.config.featured.advanced.forEach(skill => {
      console.log(`  • ${skill}`);
    });
  }

  getSkillInfo(skillName) {
    console.log(`ℹ️ 技能信息: ${skillName}`);
    
    // 读取技能的 SKILL.md 文件
    const skillPath = join(SKILLS_DIR, skillName, 'SKILL.md');
    if (existsSync(skillPath)) {
      const content = readFileSync(skillPath, 'utf8');
      console.log(content);
    } else {
      console.log(`❌ 技能 ${skillName} 未找到或缺少说明文档`);
    }
  }

  checkHealth() {
    console.log('🏥 系统健康检查');
    
    // 检查已安装技能
    const installedSkills = this.getInstalledSkills();
    console.log(`✅ 已安装技能数量: ${installedSkills.length}`);
    
    // 检查 ClawHub CLI
    if (existsSync(CLAWHUB_BIN)) {
      console.log('✅ ClawHub CLI 已安装');
    } else {
      console.log('❌ ClawHub CLI 未找到');
    }
    
    // 检查配置文件
    if (existsSync(CONFIG_FILE)) {
      console.log('✅ 配置文件存在');
    } else {
      console.log('❌ 配置文件不存在，将创建默认配置');
      this.saveConfig();
    }
  }

  getInstalledSkills() {
    try {
      const result = execSync(`ls ${SKILLS_DIR}`, { encoding: 'utf8' });
      return result.split('\n').filter(name => name && !name.startsWith('.'));
    } catch (error) {
      console.warn('无法获取已安装技能列表:', error.message);
      return [];
    }
  }

  showHelp() {
    console.log(`
🦞 Awesome OpenClaw Skills Manager 使用说明

🔍 搜索技能:
  search <query> [--category <category>] [--top-rated]

📋 列表技能:
  list [--installed]

📦 管理技能:
  install <skill-name> [--version <version>]
  update <skill-name> [--version <version>] [--force]
  update-all
  uninstall <skill-name>

ℹ️ 技能信息:
  info <skill-name>

🏥 系统检查:
  health

⋆️ 特色功能:
  featured

🎯 示例:
  search "weather" --top-rated
  list --installed
  install coding-agent
  update --all
  info weather
    `);
  }
}

// 命令行接口
function main() {
  const args = process.argv.slice(2);
  const manager = new AwesomeSkillsManager();

  if (args.length === 0) {
    manager.showHelp();
    return;
  }

  const command = args[0];
  const subCommand = args[1];

  switch (command) {
    case 'search':
      const query = subCommand || '';
      const options = {
        category: args.includes('--category') ? args[args.indexOf('--category') + 1] : null,
        topRated: args.includes('--top-rated')
      };
      manager.searchSkills(query, options);
      break;

    case 'list':
      manager.listSkills({ installed: args.includes('--installed') });
      break;

    case 'install':
      if (!subCommand) {
        console.error('❌ 请指定要安装的技能名称');
        return;
      }
      const version = args.includes('--version') ? args[args.indexOf('--version') + 1] : null;
      manager.installSkill(subCommand, version);
      break;

    case 'update':
      if (!subCommand) {
        manager.updateAllSkills();
      } else {
        const options = {
          version: args.includes('--version') ? args[args.indexOf('--version') + 1] : null,
          force: args.includes('--force')
        };
        manager.updateSkill(subCommand, options);
      }
      break;

    case 'uninstall':
      if (!subCommand) {
        console.error('❌ 请指定要卸载的技能名称');
        return;
      }
      manager.uninstallSkill(subCommand);
      break;

    case 'info':
      if (!subCommand) {
        console.error('❌ 请指定技能名称');
        return;
      }
      manager.getSkillInfo(subCommand);
      break;

    case 'health':
      manager.checkHealth();
      break;

    case 'featured':
      manager.displayFeaturedSkills();
      break;

    case 'help':
    default:
      manager.showHelp();
      break;
  }
}

if (require.main === module) {
  main();
}

module.exports = AwesomeSkillsManager;