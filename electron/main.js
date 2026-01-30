const { app, BrowserWindow, ipcMain } = require("electron")
const WebSocket = require("ws")

let mainWindow
let ws

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 800,
    height: 600,
    webPreferences: {
      preload: __dirname + "/preload.js"
    }
  })
  mainWindow.loadFile("index.html")
}

function connectPython() {
  ws = new WebSocket("ws://127.0.0.1:8765")

  ws.on("open", () => {
    console.log("Connected to Python")
    ws.send("hi")
  })

  ws.on("message", msg => {
    mainWindow.webContents.send("python-msg", msg.toString())
  })

  ws.on("close", () => {
    console.log("Python disconnected — retrying...")
    setTimeout(connectPython, 1000)
  })

  ws.on("error", () => {})
}

app.whenReady().then(() => {
  createWindow()
  connectPython()
})

app.on("before-quit", () => {
  if (ws && ws.readyState === 1) {
    ws.send("shutdown")
  }
})

ipcMain.on("to-python", (_, msg) => {
  if (ws && ws.readyState === 1) {
    ws.send(msg)
  }
})