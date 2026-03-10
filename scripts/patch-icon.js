/**
 * Pós-build: embarca o ícone no AutoDeck.exe usando rcedit.
 * Contorna a limitação de symlinks do winCodeSign no Windows sem admin.
 */

const { execSync } = require("child_process");
const path = require("path");
const fs = require("fs");

const ROOT = path.resolve(__dirname, "..");
const EXE_PATH = path.join(ROOT, "release", "win-unpacked", "AutoDeck.exe");
const ICON_PATH = path.join(ROOT, "build", "icon.ico");

function findRcedit() {
  const cacheBase = path.join(
    process.env.LOCALAPPDATA || "",
    "electron-builder",
    "Cache",
    "winCodeSign"
  );

  if (!fs.existsSync(cacheBase)) return null;

  for (const entry of fs.readdirSync(cacheBase)) {
    const rcedit = path.join(cacheBase, entry, "rcedit-x64.exe");
    if (fs.existsSync(rcedit)) return rcedit;
  }

  return null;
}

function findRceditFromNodeModules() {
  try {
    return require.resolve("rcedit/bin/rcedit-x64.exe");
  } catch {
    return null;
  }
}

if (!fs.existsSync(EXE_PATH)) {
  console.error(`AutoDeck.exe não encontrado: ${EXE_PATH}`);
  process.exit(1);
}

if (!fs.existsSync(ICON_PATH)) {
  console.error(`Ícone não encontrado: ${ICON_PATH}`);
  process.exit(1);
}

const rcedit = findRcedit() || findRceditFromNodeModules();
if (!rcedit) {
  console.error("rcedit não encontrado no cache do electron-builder.");
  console.error("Instale com: npm install rcedit");
  process.exit(1);
}

console.log("Embarcando ícone no AutoDeck.exe...");
console.log(`  rcedit: ${rcedit}`);
console.log(`  exe:    ${EXE_PATH}`);
console.log(`  icon:   ${ICON_PATH}`);

try {
  execSync(`"${rcedit}" "${EXE_PATH}" --set-icon "${ICON_PATH}"`, {
    stdio: "inherit",
  });
  console.log("Ícone embarcado com sucesso!");
} catch (e) {
  console.error("Falha ao embarcar ícone:", e.message);
  process.exit(1);
}
