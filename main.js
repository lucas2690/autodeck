const { app, BrowserWindow, ipcMain, dialog, shell, protocol, net } = require("electron");
const { spawn } = require("child_process");
const path = require("path");

protocol.registerSchemesAsPrivileged([
  { scheme: "autodeck", privileges: { stream: true, bypassCSP: true } },
]);

let pyProcess = null;
const pending = {};
let msgId = 0;

function getResourcePath(...segments) {
  if (app.isPackaged) {
    return path.join(process.resourcesPath, "backend", ...segments);
  }
  return path.join(__dirname, ...segments);
}

function startPython() {
  let cmd, args;

  if (app.isPackaged) {
    cmd = getResourcePath("backend.exe");
    args = [];
  } else {
    cmd = "python";
    args = [path.join(__dirname, "backend/main.py")];
  }

  pyProcess = spawn(cmd, args, {
    stdio: ["pipe", "pipe", "pipe"],
    env: { ...process.env, PYTHONIOENCODING: "utf-8" },
    cwd: app.isPackaged ? path.join(process.resourcesPath, "backend") : undefined,
  });

  let buffer = "";
  pyProcess.stdout.on("data", (raw) => {
    buffer += raw.toString("utf-8");
    const lines = buffer.split("\n");
    buffer = lines.pop();
    for (const line of lines) {
      if (!line.trim()) continue;
      try {
        const { _id, ...result } = JSON.parse(line);
        if (pending[_id]) {
          pending[_id](result);
          delete pending[_id];
        }
      } catch {}
    }
  });

  pyProcess.stderr.on("data", (d) => console.error("[Python]", d.toString()));
  pyProcess.on("exit", (code) => console.log("[Python] exited with code", code));
}

function callPython(cmd) {
  return new Promise((resolve, reject) => {
    const id = ++msgId;
    pending[id] = resolve;
    const payload = JSON.stringify({ ...cmd, _id: id }) + "\n";
    try {
      pyProcess.stdin.write(payload);
    } catch (e) {
      delete pending[id];
      reject(new Error("Python process not available"));
    }
  });
}

function getIconPath() {
  if (app.isPackaged) {
    return path.join(process.resourcesPath, "icon.ico");
  }
  return path.join(__dirname, "build/icon.ico");
}

app.whenReady().then(() => {
  protocol.handle("autodeck", (request) => {
    const filePath = decodeURIComponent(request.url.slice("autodeck://".length));
    const resolved = app.isPackaged
      ? path.join(process.resourcesPath, filePath)
      : path.join(__dirname, filePath);
    return net.fetch("file://" + resolved);
  });

  startPython();

  const win = new BrowserWindow({
    width: 1440,
    height: 900,
    minWidth: 1200,
    icon: getIconPath(),
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  win.setMenuBarVisibility(false);

  const isDev = !app.isPackaged;
  if (isDev) {
    win.loadURL("http://localhost:5173");
  } else {
    win.loadFile(path.join(process.resourcesPath, "frontend", "index.html"));
  }
});

ipcMain.handle("py:call", (_, cmd) => callPython(cmd));

ipcMain.handle("dialog:save", (_, opts) =>
  dialog.showSaveDialog(opts).then((r) => r.filePath ?? null)
);

ipcMain.handle("dialog:message", (_, opts) =>
  dialog.showMessageBox(opts).then((r) => r.response)
);

ipcMain.handle("shell:openPath", (_, filePath) => shell.openPath(filePath));

app.on("window-all-closed", () => {
  pyProcess?.kill();
  if (process.platform !== "darwin") app.quit();
});
