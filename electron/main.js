const { app, BrowserWindow, session, shell } = require('electron');
const path = require('path');
const fs = require('fs');
const { spawn, execFile } = require('child_process');

let mainWindow = null;
let backendProcess = null;

function startBackend() {
  const port = '8765';
  if (app.isPackaged) {
    const exePath = path.join(process.resourcesPath, 'backend', 'pixelbeam_backend.exe');
    if (fs.existsSync(exePath)) {
      backendProcess = spawn(exePath, ['--server', '--port', port], {
        windowsHide: true,
        stdio: 'ignore',
      });
      backendProcess.on('error', (err) => {
        console.error('Failed to start bundled backend:', err);
      });
    }
  } else {
    const pyScript = path.join(__dirname, '..', 'backend', 'openpixel_ai_agent.py');
    if (fs.existsSync(pyScript)) {
      const pyCmd = process.platform === 'win32' ? 'python' : 'python3';
      backendProcess = spawn(pyCmd, [pyScript, '--server', '--port', port], {
        windowsHide: true,
        stdio: 'ignore',
      });
      backendProcess.on('error', (err) => {
        console.error('Failed to start dev Python backend:', err);
      });
    }
  }
}

function stopBackend() {
  if (!backendProcess || !backendProcess.pid) return;
  const pid = backendProcess.pid;
  backendProcess = null;
  try {
    if (process.platform === 'win32') {
      execFile('taskkill', ['/pid', String(pid), '/f', '/t'], { windowsHide: true }, () => {});
    } else {
      process.kill(pid, 'SIGTERM');
    }
  } catch (_) {
    // Process may already have exited
  }
}

function createWindow() {
  const iconPath = path.join(__dirname, '..', 'assets', 'icon.png');
  mainWindow = new BrowserWindow({
    width: 1440,
    height: 900,
    minWidth: 1024,
    minHeight: 680,
    title: 'Pixel Beam Studio',
    icon: fs.existsSync(iconPath) ? iconPath : undefined,
    autoHideMenuBar: true,
    backgroundColor: '#0b0f19',
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false,
      webSecurity: true,
    },
  });

  // Grant permissions needed by Pixel Beam Studio (WebAudio, MediaRecorder, Clipboard, Serial)
  session.defaultSession.setPermissionRequestHandler((_webContents, permission, callback) => {
    const allowed = new Set([
      'media',
      'audioCapture',
      'videoCapture',
      'clipboard-read',
      'clipboard-sanitized-write',
      'notifications',
      'fullscreen',
    ]);
    callback(allowed.has(permission));
  });

  session.defaultSession.setDevicePermissionHandler((details) => {
    if (details.deviceType === 'serial' || details.deviceType === 'usb' || details.deviceType === 'hid') {
      return true;
    }
    return false;
  });

  mainWindow.webContents.session.on('select-serial-port', (event, portList, _webContents, callback) => {
    event.preventDefault();
    if (portList && portList.length > 0) {
      callback(portList[0].portId);
    } else {
      callback('');
    }
  });

  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (url.startsWith('http://') || url.startsWith('https://')) {
      shell.openExternal(url);
      return { action: 'deny' };
    }
    return { action: 'allow' };
  });

  const indexPath = path.join(__dirname, '..', 'www', 'index.html');
  mainWindow.loadFile(indexPath);

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

app.whenReady().then(() => {
  startBackend();
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('before-quit', () => {
  stopBackend();
});

app.on('window-all-closed', () => {
  stopBackend();
  if (process.platform !== 'darwin') {
    app.quit();
  }
});
