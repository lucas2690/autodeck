/**
 * Build do backend Python com PyInstaller.
 * Gera o executável em dist/backend/.
 */

const { execSync } = require("child_process");
const path = require("path");
const fs = require("fs");

const ROOT = path.resolve(__dirname, "..");
const DIST_BACKEND = path.join(ROOT, "dist", "backend");
const SPEC_FILE = path.join(ROOT, "backend.spec");

function run(cmd, label) {
  console.log(`\n=== ${label} ===`);
  console.log(`> ${cmd}\n`);
  execSync(cmd, { stdio: "inherit", cwd: ROOT });
}

function ensureDir(dir) {
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true });
  }
}

console.log("╔══════════════════════════════════════╗");
console.log("║   AutoDeck — Build Backend Python    ║");
console.log("╚══════════════════════════════════════╝");

if (fs.existsSync(DIST_BACKEND)) {
  console.log("\nLimpando build anterior do backend...");
  fs.rmSync(DIST_BACKEND, { recursive: true, force: true });
}

ensureDir(path.join(ROOT, "dist"));

run(
  `python -m PyInstaller "${SPEC_FILE}" --distpath "${path.join(ROOT, "dist")}" --workpath "${path.join(ROOT, "dist", "build-temp")}" --noconfirm`,
  "PyInstaller"
);

const buildTemp = path.join(ROOT, "dist", "build-temp");
if (fs.existsSync(buildTemp)) {
  console.log("\nLimpando arquivos temporários...");
  fs.rmSync(buildTemp, { recursive: true, force: true });
}

const exePath = path.join(DIST_BACKEND, "backend.exe");
if (fs.existsSync(exePath)) {
  const stats = fs.statSync(exePath);
  const sizeMB = (stats.size / 1024 / 1024).toFixed(1);
  console.log(`\n✓ Backend compilado com sucesso!`);
  console.log(`  ${exePath} (${sizeMB} MB)`);
} else {
  console.error("\n✗ Erro: backend.exe não encontrado!");
  process.exit(1);
}
