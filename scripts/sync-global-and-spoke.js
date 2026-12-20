const fs = require('fs');
const path = require('path');

const repoRoot = path.join(__dirname, '..');
const userHome = process.env.USERPROFILE || process.env.HOME;
const globalConfigRules = path.join(userHome, '.gemini', 'config', 'rules');
const globalConfigAgents = path.join(userHome, '.gemini', 'config', 'AGENTS.md');
const adminSunjayaRules = path.join('C:', 'Users', 'ASUS', 'Documents', 'Web Dev', 'sunjaya', 'Roleback', 'admin-sunjaya-dev', '.agents', 'rules');
const forceSkillsSync = process.argv.includes('--force-skills');
const targetArgIdx = process.argv.indexOf('--target');
const syncTarget = (targetArgIdx !== -1 && process.argv[targetArgIdx + 1] ? process.argv[targetArgIdx + 1] : 'antigravity').toLowerCase();
const validTargets = new Set(['antigravity', 'claude', 'codex', 'all']);
if (!validTargets.has(syncTarget)) {
  console.error(`❌ Invalid --target "${syncTarget}". Supported targets: antigravity | claude | codex | all`);
  process.exit(1);
}
const enableAntigravity = syncTarget === 'antigravity' || syncTarget === 'all';
const enableClaude = syncTarget === 'claude' || syncTarget === 'all';
const enableCodex = syncTarget === 'codex' || syncTarget === 'all';

// 0. Compute live dynamic counts from repository ground truth
const rootSkillsDir = path.join(repoRoot, 'skills');
const actualSkillDirs = fs.existsSync(rootSkillsDir)
  ? fs.readdirSync(rootSkillsDir, { withFileTypes: true }).filter(e => e.isDirectory()).map(e => e.name)
  : [];
const actualSkillCount = actualSkillDirs.length;

const rolesDir = path.join(repoRoot, '01-roles');
const roleTiers = ['orchestration', 'builders', 'reviewers', 'governance'];
const actualRoleCount = roleTiers.reduce((sum, tier) => {
  const dir = path.join(rolesDir, tier);
  if (!fs.existsSync(dir)) return sum;
  return sum + fs.readdirSync(dir).filter(f => f.endsWith('.md')).length;
}, 0);

const caseIndexPath = path.join(repoRoot, '04-case-bank', 'index.json');
const actualCaseCount = fs.existsSync(caseIndexPath)
  ? (JSON.parse(fs.readFileSync(caseIndexPath, 'utf8')).cases || []).length
  : 0;

console.log(`📊 Live Master Hub Inventory: ${actualSkillCount} skills | ${actualRoleCount} roles | ${actualCaseCount} verified cases`);

// 0b. Auto-sync live dynamic counts in governance docs to prevent drift
function syncCountsInFile(relPath, replacements) {
  const fullPath = path.join(repoRoot, relPath);
  if (!fs.existsSync(fullPath)) return;
  const original = fs.readFileSync(fullPath, 'utf8');
  let updated = original;
  for (const [pattern, replacement] of replacements) {
    updated = updated.replace(pattern, replacement);
  }
  if (updated !== original) {
    fs.writeFileSync(fullPath, updated, 'utf8');
    console.log(`✅ Auto-synced live counts in ${relPath}`);
  }
}

syncCountsInFile('AGENTS.md', [
  [/\b\d+ katalog skill\b/g, `${actualSkillCount} katalog skill`],
  [/## 4\. Katalog \d+ Skill Terdaftar/g, `## 4. Katalog ${actualSkillCount} Skill Terdaftar`],
  [/memanfaatkan \d+ skill terdaftar/g, `memanfaatkan ${actualSkillCount} skill terdaftar`],
  [/\*\*\d+ Kasus Produksi Terverifikasi\*\*/g, `**${actualCaseCount} Kasus Produksi Terverifikasi**`],
  [/4-Tier Hirarki Peran \(\d+ Spesialis\)/g, `4-Tier Hirarki Peran (${actualRoleCount} Spesialis)`]
]);

syncCountsInFile('README.md', [
  [/\*\*\d+ Skills\*\*/g, `**${actualSkillCount} Skills**`],
  [/\*\*\d+ Roles\*\*/g, `**${actualRoleCount} Roles**`],
  [/\*\*\d+ Verified Cases\*\*/g, `**${actualCaseCount} Verified Cases**`],
  [/## 5\. Ekosistem \d+ Skill Terdaftar/g, `## 5. Ekosistem ${actualSkillCount} Skill Terdaftar`],
  [/Seluruh \*\*\d+ skill\*\*/g, `Seluruh **${actualSkillCount} skill**`],
  [/\(Total \d+ Roles\)/g, `(Total ${actualRoleCount} Roles)`]
]);

syncCountsInFile(path.join('.agents', 'README.md'), [
  [/diperkuat oleh \d+ skill terdaftar/g, `diperkuat oleh ${actualSkillCount} skill terdaftar`],
  [/\(\d+ kasus produksi terverifikasi\)/g, `(${actualCaseCount} kasus produksi terverifikasi)`]
]);

syncCountsInFile(path.join('05-spoke-template', 'AGENTS.md'), [
  [/dan \d+ skill global\b/g, `dan ${actualSkillCount} skill global`],
  [/dari \*\*\d+ skill global\*\*/g, `dari **${actualSkillCount} skill global**`]
]);

syncCountsInFile(path.join('knowledge', 'spoke-adoption-guide.md'), [
  [/• \d+ Skills Global/g, `• ${actualSkillCount} Skills Global`],
  [/• \d+ Case Bank/g, `• ${actualCaseCount} Case Bank`],
  [/• \d+ Roles &/g, `• ${actualRoleCount} Roles &`],
  [/dari \*\*\d+ skill global\*\*/g, `dari **${actualSkillCount} skill global**`]
]);

syncCountsInFile(path.join('knowledge', 'hub-and-spoke-sync.md'), [
  [/• \d+ Roles &/g, `• ${actualRoleCount} Roles &`],
  [/• \d+ Skills &/g, `• ${actualSkillCount} Skills &`],
  [/• \d+ Verified Production Cases/g, `• ${actualCaseCount} Verified Production Cases`],
  [/katalog \d+ skill\b/g, `katalog ${actualSkillCount} skill`],
  [/Hirarki Peran \(\d+ Spesialis\)/g, `Hirarki Peran (${actualRoleCount} Spesialis)`]
]);

// 1. Ensure directories exist
if (!fs.existsSync(globalConfigRules)) {
  fs.mkdirSync(globalConfigRules, { recursive: true });
}

// 2. Concise zero-overlap bridge for agentic-ai-orchestration.md (prevents duplicating AGENTS.md & saves ~19KB/session)
const orchestrationContent = `# Multi-Agent Orchestration Bridge (Agentic AI)

> **Zero-Overlap Global Pointer (${actualRoleCount} Roles | ${actualSkillCount} Skills | ${actualCaseCount} Verified Cases)**: Single Source of Truth orkestrasi, 4-tier peran, 13 aturan always-on, dan peta 7 klaster modular berada di \`~/.gemini/config/AGENTS.md\` (< 20 KB, 0 truncation). File ini sengaja dijaga ringkas agar tidak menduplikasi \`AGENTS.md\` dan menjaga total aturan global tetap aman di bawah budget 20.000 token.

## Peta Rujukan Cepat Global (\`~/.gemini/config/\`)
- **Core Router & 13 Aturan Inti**: \`~/.gemini/config/AGENTS.md\` (OODA, *No Self-Review*, *Local Rules Precedence*, Visual-First, 4-Pilar Cognitive Mentor, Core Flow/Edge-Case, Commercial Core-Value, File Size Cap \`<= 1.500\`, Docs V3, Post-Dev Visual Recap, & Production Hardening Suite).
- **4 Pilar Always-On**: \`rules/00-core-guardrails.md\`, \`rules/01-workflow-discipline.md\`, \`rules/02-cognitive-mentor.md\`, \`rules/03-commercial-value-lens.md\`.
- **UI & Visual Guardrails**: \`rules/30-ui-component-reasoning.md\`, \`rules/32-visual-first-engineering.md\`.
- **Katalog Modular ${actualSkillCount} Skill**: \`knowledge/catalog/01..07-*.md\` + on-demand \`skills/<nama>/SKILL.md\`.
- **Utility Scripts**: \`scripts/check-file-size.mjs\`, \`skills/cognitive-mentor/scripts/learning_vault.py\`, \`skills/commercial-value-strategist/scripts/value_calc.py\`.
`;

const uiReasoningSrc = path.join(repoRoot, 'rules', '30-ui-component-reasoning.md');
const coreGuardrailsSrc = path.join(repoRoot, 'rules', '00-core-guardrails.md');
const workflowDisciplineSrc = path.join(repoRoot, 'rules', '01-workflow-discipline.md');
const cognitiveMentorSrc = path.join(repoRoot, 'rules', '02-cognitive-mentor.md');
const commercialValueSrc = path.join(repoRoot, 'rules', '03-commercial-value-lens.md');
const visualFirstSrc = path.join(repoRoot, 'rules', '32-visual-first-engineering.md');
const masterAgentsMd = path.join(repoRoot, 'AGENTS.md');

if (enableAntigravity) {
  fs.mkdirSync(globalConfigRules, { recursive: true });
  fs.writeFileSync(path.join(globalConfigRules, 'agentic-ai-orchestration.md'), orchestrationContent, 'utf8');
  console.log('✅ Updated ~/.gemini/config/rules/agentic-ai-orchestration.md');

  // 3. Copy universal rules to global config rules
  [
    { src: uiReasoningSrc, name: '30-ui-component-reasoning.md' },
    { src: coreGuardrailsSrc, name: '00-core-guardrails.md' },
    { src: workflowDisciplineSrc, name: '01-workflow-discipline.md' },
    { src: cognitiveMentorSrc, name: '02-cognitive-mentor.md' },
    { src: commercialValueSrc, name: '03-commercial-value-lens.md' },
    { src: visualFirstSrc, name: '32-visual-first-engineering.md' }
  ].forEach(item => {
    if (fs.existsSync(item.src)) {
      fs.copyFileSync(item.src, path.join(globalConfigRules, item.name));
      console.log('✅ Copied ' + item.name + ' to ~/.gemini/config/rules/');
    }
  });

  // 4. Sync AGENTS.md to global AGENTS.md
  if (fs.existsSync(masterAgentsMd)) {
    fs.copyFileSync(masterAgentsMd, globalConfigAgents);
    console.log('✅ Synced master AGENTS.md to ~/.gemini/config/AGENTS.md');
  }
}

// 5. Sync ALL rules, knowledge (including knowledge/catalog/), workflows from root to .agents/, 05-spoke-template/, & global catalog
function syncMarkdownTree(srcDir, dstDir) {
  if (!fs.existsSync(srcDir)) return;
  fs.mkdirSync(dstDir, { recursive: true });
  fs.readdirSync(srcDir, { withFileTypes: true }).forEach(entry => {
    const srcPath = path.join(srcDir, entry.name);
    const dstPath = path.join(dstDir, entry.name);
    if (entry.isDirectory()) {
      syncMarkdownTree(srcPath, dstPath);
    } else if (entry.name.endsWith('.md')) {
      fs.copyFileSync(srcPath, dstPath);
    }
  });
}

['rules', 'knowledge', 'workflows'].forEach(folder => {
  const rootDir = path.join(repoRoot, folder);
  const agentDir = path.join(repoRoot, '.agents', folder);
  const spokeDir = path.join(repoRoot, '05-spoke-template', folder);

  if (fs.existsSync(rootDir)) {
    if (fs.existsSync(agentDir)) syncMarkdownTree(rootDir, agentDir);
    if (fs.existsSync(spokeDir)) syncMarkdownTree(rootDir, spokeDir);
    console.log('✅ Synced all ' + folder + '/**/*.md to .agents/' + folder + '/ and 05-spoke-template/' + folder + '/');
  }
});

// 5a. Sync modular skill catalogs to ~/.gemini/config/knowledge/catalog/ so global AGENTS.md links resolve everywhere
const rootCatalogDir = path.join(repoRoot, 'knowledge', 'catalog');
const globalCatalogDir = path.join(userHome, '.gemini', 'config', 'knowledge', 'catalog');
if (enableAntigravity && fs.existsSync(rootCatalogDir)) {
  syncMarkdownTree(rootCatalogDir, globalCatalogDir);
  console.log('✅ Synced knowledge/catalog/*.md to ~/.gemini/config/knowledge/catalog/');
}

// 5b. Sync scripts from root scripts/ to internal .agents/scripts/, 05-spoke-template/scripts/, & global scripts
const rootScriptsDir = path.join(repoRoot, 'scripts');
const agentScriptsDir = path.join(repoRoot, '.agents', 'scripts');
const spokeScriptsDir = path.join(repoRoot, '05-spoke-template', 'scripts');
const globalScriptsDir = path.join(userHome, '.gemini', 'config', 'scripts');

if (!fs.existsSync(agentScriptsDir)) fs.mkdirSync(agentScriptsDir, { recursive: true });
if (!fs.existsSync(spokeScriptsDir)) fs.mkdirSync(spokeScriptsDir, { recursive: true });

['qa-kernel.php', 'check-file-size.mjs'].forEach(scriptFile => {
  const src = path.join(rootScriptsDir, scriptFile);
  if (fs.existsSync(src)) {
    fs.copyFileSync(src, path.join(agentScriptsDir, scriptFile));
    fs.copyFileSync(src, path.join(spokeScriptsDir, scriptFile));
    if (enableAntigravity && scriptFile === 'check-file-size.mjs') {
      fs.mkdirSync(globalScriptsDir, { recursive: true });
      fs.copyFileSync(src, path.join(globalScriptsDir, scriptFile));
    }
    console.log('✅ Synced script ' + scriptFile + ' to .agents/scripts/ and 05-spoke-template/scripts/');
  }
});

// 5c. Sync skills from root skills/ to .agents/skills/ and ~/.gemini/config/skills/
// Full copy when skill directory is missing (or --force-skills); incremental sync for SKILL.md, AGENTIC_ROUTING.md, and references/*.md
const agentSkillsDir = path.join(repoRoot, '.agents', 'skills');
const globalConfigSkills = path.join(userHome, '.gemini', 'config', 'skills');

function syncFileIfChanged(srcFile, dstFile) {
  if (!fs.existsSync(srcFile)) return false;
  if (fs.existsSync(dstFile)) {
    const srcBuf = fs.readFileSync(srcFile);
    const dstBuf = fs.readFileSync(dstFile);
    if (srcBuf.equals(dstBuf)) return false;
  }
  fs.mkdirSync(path.dirname(dstFile), { recursive: true });
  fs.copyFileSync(srcFile, dstFile);
  return true;
}

function syncSkillKeyDocs(srcSkill, targetSkill) {
  let updated = 0;
  for (const name of ['SKILL.md', 'AGENTIC_ROUTING.md']) {
    if (syncFileIfChanged(path.join(srcSkill, name), path.join(targetSkill, name))) {
      updated++;
    }
  }
  const srcRefs = path.join(srcSkill, 'references');
  if (fs.existsSync(srcRefs) && fs.statSync(srcRefs).isDirectory()) {
    for (const file of fs.readdirSync(srcRefs)) {
      if (file.endsWith('.md')) {
        if (syncFileIfChanged(path.join(srcRefs, file), path.join(targetSkill, 'references', file))) {
          updated++;
        }
      }
    }
  }
  return updated;
}

if (fs.existsSync(rootSkillsDir)) {
  let updatedAgentDocs = 0;
  let updatedGlobalDocs = 0;
  actualSkillDirs.forEach(skillName => {
    const srcSkill = path.join(rootSkillsDir, skillName);
    const targetAgentSkill = path.join(agentSkillsDir, skillName);
    const targetGlobalSkill = path.join(globalConfigSkills, skillName);

    if (forceSkillsSync || !fs.existsSync(targetAgentSkill)) {
      fs.cpSync(srcSkill, targetAgentSkill, { recursive: true, force: true });
      console.log('✅ Synced skill ' + skillName + ' to .agents/skills/');
    } else {
      updatedAgentDocs += syncSkillKeyDocs(srcSkill, targetAgentSkill);
    }

    if (enableAntigravity) {
      if (forceSkillsSync || !fs.existsSync(targetGlobalSkill)) {
        fs.cpSync(srcSkill, targetGlobalSkill, { recursive: true, force: true });
        console.log('✅ Synced skill ' + skillName + ' to ~/.gemini/config/skills/');
      } else {
        updatedGlobalDocs += syncSkillKeyDocs(srcSkill, targetGlobalSkill);
      }
    }
  });
  if (updatedAgentDocs > 0) console.log(`✅ Incrementally updated ${updatedAgentDocs} modified skill doc(s) in .agents/skills/`);
  if (enableAntigravity && updatedGlobalDocs > 0) console.log(`✅ Incrementally updated ${updatedGlobalDocs} modified skill doc(s) in ~/.gemini/config/skills/`);
}

// 5d. Optional multi-platform global sync (--target claude | codex | all)
function syncExternalAgentPlatform(label, baseDir, rootEntryName) {
  const rulesDir = path.join(baseDir, 'rules');
  const catalogDir = path.join(baseDir, 'knowledge', 'catalog');
  const skillsDir = path.join(baseDir, 'skills');
  fs.mkdirSync(rulesDir, { recursive: true });
  fs.mkdirSync(skillsDir, { recursive: true });

  if (fs.existsSync(masterAgentsMd)) {
    fs.copyFileSync(masterAgentsMd, path.join(rulesDir, 'agentic-ai-governance.md'));
    const entryPath = path.join(baseDir, rootEntryName);
    if (!fs.existsSync(entryPath)) {
      fs.copyFileSync(masterAgentsMd, entryPath);
      console.log(`✅ Created initial ~/${path.basename(baseDir)}/${rootEntryName} for ${label}`);
    }
  }
  if (fs.existsSync(rootCatalogDir)) {
    syncMarkdownTree(rootCatalogDir, catalogDir);
  }
  let updatedDocs = 0;
  let copiedCount = 0;
  actualSkillDirs.forEach(skillName => {
    const srcSkill = path.join(rootSkillsDir, skillName);
    const dstSkill = path.join(skillsDir, skillName);
    if (forceSkillsSync || !fs.existsSync(dstSkill)) {
      fs.cpSync(srcSkill, dstSkill, { recursive: true, force: true });
      copiedCount++;
    } else {
      updatedDocs += syncSkillKeyDocs(srcSkill, dstSkill);
    }
  });
  console.log(`✅ Synced ${label} (~/${path.basename(baseDir)}/): rules + catalog + ${copiedCount} copied / ${updatedDocs} updated skill doc(s)`);
}

if (enableClaude) {
  syncExternalAgentPlatform('Claude Code', path.join(userHome, '.claude'), 'CLAUDE.md');
}
if (enableCodex) {
  syncExternalAgentPlatform('OpenAI Codex CLI', path.join(userHome, '.codex'), 'AGENTS.md');
}

// 6. Sync compatible universal rules & blueprints to optional local companion project (skipped silently if absent)
if (enableAntigravity && fs.existsSync(adminSunjayaRules)) {
  if (fs.existsSync(uiReasoningSrc)) fs.copyFileSync(uiReasoningSrc, path.join(adminSunjayaRules, '30-ui-component-reasoning.md'));
  if (fs.existsSync(visualFirstSrc)) fs.copyFileSync(visualFirstSrc, path.join(adminSunjayaRules, '32-visual-first-engineering.md'));
  const adminSunjayaKnowledge = path.join('C:', 'Users', 'ASUS', 'Documents', 'Web Dev', 'sunjaya', 'Roleback', 'admin-sunjaya-dev', '.agents', 'knowledge');
  const spViewsKnowledgeSrc = path.join(repoRoot, 'knowledge', 'stored-procedures-and-views.md');
  const teamAlignKnowledgeSrc = path.join(repoRoot, 'knowledge', 'team-alignment-framework.md');
  if (fs.existsSync(adminSunjayaKnowledge)) {
    if (fs.existsSync(spViewsKnowledgeSrc)) fs.copyFileSync(spViewsKnowledgeSrc, path.join(adminSunjayaKnowledge, 'stored-procedures-and-views.md'));
    if (fs.existsSync(teamAlignKnowledgeSrc)) fs.copyFileSync(teamAlignKnowledgeSrc, path.join(adminSunjayaKnowledge, 'team-alignment-framework.md'));
  }
  console.log('✅ Synced compatible universal rules and blueprints to local companion project');
}

console.log(`🎉 Global & Spoke synchronization complete! (target: ${syncTarget})`);
