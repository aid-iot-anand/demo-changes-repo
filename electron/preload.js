


const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("ipc", {
  send: (data) => ipcRenderer.send("to-python", data),
  onMessage: (callback) => ipcRenderer.on("from-python", (event, msg) => callback(msg))
});
