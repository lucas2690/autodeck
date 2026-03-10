const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("autodeck", {
  call: (cmd) => ipcRenderer.invoke("py:call", cmd),
  saveDialog: (opts) => ipcRenderer.invoke("dialog:save", opts),
  messageDialog: (opts) => ipcRenderer.invoke("dialog:message", opts),
  openPath: (p) => ipcRenderer.invoke("shell:openPath", p),
});
