const { contextBridge, ipcRenderer } = require("electron")

contextBridge.exposeInMainWorld("ipc", {
  send: (msg) => ipcRenderer.send("to-python", msg),
  onMessage: (cb) => ipcRenderer.on("python-msg", (_, msg) => cb(msg))
})