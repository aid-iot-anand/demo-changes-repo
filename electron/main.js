const { app, BrowserWindow } = require("electron");
const { spawn } = require("child_process");
const WebSocket = require("ws");
const path = require("path");

let pythonProcess;
let ws;

function createWindow() {
  const win = new BrowserWindow({ width: 1200, height: 800 });
  win.loadURL("index.html");
}

function startPython() {
  pythonProcess = spawn("python", ["ipc_server.py"], {
    cwd: __dirname
  });

  pythonProcess.stdout.on("data", d => console.log("[PY]", d.toString()));
  pythonProcess.stderr.on("data", d => console.log("[PY ERR]", d.toString()));
  pythonProcess.on("exit", code => console.log("Python exited:", code));

  setTimeout(connectWS, 1200);
}

function connectWS() {
  ws = new WebSocket("ws://127.0.0.1:8765");

  ws.on("open", () => {
    console.log("Connected to Python");
    ws.send("hi");
  });

  ws.on("message", msg => console.log("From Python:", msg.toString()));
}

app.whenReady().then(() => {
  startPython();
  createWindow();
});

app.on("before-quit", e => {
  e.preventDefault();

  console.log("Requesting Python shutdown...");

  if (ws && ws.readyState === 1) {
    ws.send("shutdown");
  }

  // Wait for python to exit before quitting Electron
  pythonProcess.once("exit", () => {
    console.log("Python fully closed");
    app.exit();
  });

  // Safety kill if python hangs
  setTimeout(() => {
    try { pythonProcess.kill(); } catch {}
    app.exit();
  }, 3000);
});