#!/usr/bin/env node
/**
 * Universal Multi-Stack Source File Size & Modularity Auditor (Rule #10).
 *
 * Enforces:
 *   - Sweet Spot (Ideal): 200 - 800 lines
 *   - Warning Zone      : > 1,000 lines (evaluate split at Review Gate)
 *   - Hard Cap          : <= 1,500 lines (new or refactored source files)
 *   - Grandfather + Boy Scout Clause via optional `.agents/file-size-baseline.json`
 *
 * Usage:
 *   node scripts/check-file-size.mjs [--changed] [--root <dir>] [--warn 1000] [--cap 1500] [--json]
 *   node .agents/scripts/check-file-size.mjs --changed
 */

import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const args = process.argv.slice(2);
function getArg(flag, fallback = null) {
  const idx = args.indexOf(flag);
  return idx !== -1 && args[idx + 1] ? args[idx + 1] : fallback;
}

const changedOnly = args.includes('--changed');
const jsonOutput = args.includes('--json');
const warnLimit = Number(getArg('--warn', '1000'));
const hardCap = Number(getArg('--cap', '1500'));

if (!Number.isFinite(warnLimit) || !Number.isFinite(hardCap) || warnLimit <= 0 || hardCap < warnLimit) {
  console.error('ERROR: Invalid --warn / --cap thresholds.');
  process.exit(2);
}

// Detect project root automatically (supports running from scripts/ or .agents/scripts/)
function detectRoot() {
  const override = getArg('--root');
  if (override) return path.resolve(override);
  const parent = path.resolve(__dirname, '..');
  if (path.basename(parent) === '.agents') {
    return path.resolve(parent, '..');
  }
  return parent;
}

const ROOT = detectRoot();

const ALLOWED_EXT = new Set([
  '.php', '.js', '.mjs', '.cjs', '.jsx', '.ts', '.tsx',
  '.vue', '.svelte', '.py', '.go', '.rs', '.java', '.kt', '.swift',
  '.css', '.scss'
]);

const IGNORED_DIRS = new Set([
  'node_modules', 'vendor', '.git', '.next', '.nuxt', '.output', '.svelte-kit',
  'dist', 'build', 'out', 'coverage', 'storage', 'scratch', 'tmp',
  '.agents', '.agent', 'skills', '05-spoke-template', '__pycache__', '.venv', 'venv'
]);

const IGNORED_PATH_PREFIXES = ['bootstrap/cache/', 'public/vendor/', 'public/build/'];

function toPosix(p) {
  return p.split(path.sep).join('/');
}

function isTrackableSourceFile(relPosix) {
  const parts = relPosix.split('/');
  if (parts.some((seg) => IGNORED_DIRS.has(seg))) return false;
  if (IGNORED_PATH_PREFIXES.some((prefix) => relPosix.startsWith(prefix))) return false;
  const base = parts[parts.length - 1].toLowerCase();
  if (base.includes('.min.') || base.endsWith('.d.ts') || base.includes('.generated.')) return false;
  const ext = path.extname(base);
  return ALLOWED_EXT.has(ext);
}

function loadGrandfatherBaseline() {
  const baselinePath = path.join(ROOT, '.agents', 'file-size-baseline.json');
  if (!fs.existsSync(baselinePath)) return {};
  try {
    const parsed = JSON.parse(fs.readFileSync(baselinePath, 'utf8'));
    if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
      return parsed.files && typeof parsed.files === 'object' ? parsed.files : parsed;
    }
  } catch (err) {
    console.error(`WARN: Failed to parse ${baselinePath}: ${err.message}`);
  }
  return {};
}

function walkDir(absDir, out = []) {
  if (!fs.existsSync(absDir)) return out;
  for (const entry of fs.readdirSync(absDir, { withFileTypes: true })) {
    if (entry.isDirectory()) {
      if (IGNORED_DIRS.has(entry.name)) continue;
      walkDir(path.join(absDir, entry.name), out);
    } else if (entry.isFile()) {
      const relPosix = toPosix(path.relative(ROOT, path.join(absDir, entry.name)));
      if (isTrackableSourceFile(relPosix)) {
        out.push(relPosix);
      }
    }
  }
  return out;
}

function getChangedFiles() {
  let raw = '';
  try {
    raw = execSync('git status --porcelain', { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
  } catch {
    return [];
  }
  const files = [];
  for (const line of raw.split(/\r?\n/)) {
    if (!line.trim()) continue;
    const status = line.slice(0, 2);
    if (status.includes('D')) continue;
    let rel = line.slice(3).trim();
    if (rel.includes(' -> ')) {
      rel = rel.split(' -> ').pop().trim();
    }
    rel = rel.replace(/^"|"$/g, '');
    const posix = toPosix(rel);
    if (isTrackableSourceFile(posix) && fs.existsSync(path.join(ROOT, posix))) {
      files.push(posix);
    }
  }
  return [...new Set(files)];
}

function countLines(relPosix) {
  const abs = path.join(ROOT, relPosix);
  if (!fs.existsSync(abs)) return 0;
  const content = fs.readFileSync(abs, 'utf8');
  if (content.length === 0) return 0;
  return content.split(/\r?\n/).length;
}

function main() {
  const baselineMap = loadGrandfatherBaseline();
  const files = changedOnly ? getChangedFiles() : walkDir(ROOT);

  const violations = [];
  const grandfatherGrowth = [];
  const grandfatherOk = [];
  const warnings = [];

  for (const file of files) {
    const lines = countLines(file);
    if (lines > hardCap) {
      if (Object.prototype.hasOwnProperty.call(baselineMap, file)) {
        const baseline = Number(baselineMap[file]);
        if (lines > baseline) {
          grandfatherGrowth.push({ file, lines, baseline, delta: lines - baseline });
        } else {
          grandfatherOk.push({ file, lines, baseline });
        }
      } else {
        violations.push({ file, lines });
      }
    } else if (lines > warnLimit) {
      warnings.push({ file, lines });
    }
  }

  violations.sort((a, b) => b.lines - a.lines);
  grandfatherGrowth.sort((a, b) => b.lines - a.lines);
  grandfatherOk.sort((a, b) => b.lines - a.lines);
  warnings.sort((a, b) => b.lines - a.lines);

  const passed = violations.length === 0 && grandfatherGrowth.length === 0;
  const payload = {
    root: ROOT,
    mode: changedOnly ? 'changed' : 'full',
    thresholds: { sweet_spot: '200-800', warn: warnLimit, hard_cap: hardCap },
    files_scanned: files.length,
    status: passed ? 'PASS' : 'FAIL',
    violations,
    grandfather_growth: grandfatherGrowth,
    warnings,
    grandfather_tracked: grandfatherOk
  };

  if (jsonOutput) {
    console.log(JSON.stringify(payload, null, 2));
    process.exit(passed ? 0 : 1);
  }

  console.log('====================================================');
  console.log(`Universal File Size Audit (${changedOnly ? 'Mode: --changed' : 'Mode: Full Scan'})`);
  console.log(`Sweet Spot: 200-800 | Warn: > ${warnLimit} | Hard Cap: <= ${hardCap}`);
  console.log('====================================================');
  console.log(`Files checked: ${files.length}`);

  if (violations.length > 0) {
    console.log(`\n[FAIL] Exceeds Hard Cap (> ${hardCap} lines) - MUST SPLIT:`);
    for (const v of violations) {
      console.log(`  - ${String(v.lines).padStart(5)} lines | ${v.file}`);
    }
  }

  if (grandfatherGrowth.length > 0) {
    console.log('\n[FAIL] Legacy File Grew (Violates Boy Scout Rule):');
    for (const g of grandfatherGrowth) {
      console.log(`  - ${String(g.lines).padStart(5)} lines (baseline ${g.baseline}, +${g.delta}) | ${g.file}`);
    }
  }

  if (warnings.length > 0) {
    console.log(`\n[WARN] Warning Zone (${warnLimit + 1} - ${hardCap} lines - Evaluate Split):`);
    for (const w of warnings) {
      console.log(`  - ${String(w.lines).padStart(5)} lines | ${w.file}`);
    }
  }

  if (!changedOnly && grandfatherOk.length > 0) {
    console.log('\n[INFO] Tracked Legacy Files (Grandfather Clause - Do Not Grow):');
    for (const g of grandfatherOk) {
      console.log(`  - ${String(g.lines).padStart(5)} lines (baseline ${g.baseline}) | ${g.file}`);
    }
  }

  if (passed) {
    console.log(`\n[PASS] No Hard Cap (<= ${hardCap} lines) violations found.`);
    process.exit(0);
  }

  process.exit(1);
}

main();
