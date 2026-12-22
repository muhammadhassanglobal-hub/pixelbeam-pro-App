const fs = require('fs');
const path = require('path');

const manifestPath = path.join(__dirname, '..', 'android', 'app', 'src', 'main', 'AndroidManifest.xml');
const resDir = path.join(__dirname, '..', 'android', 'app', 'src', 'main', 'res');
const iconSrc = path.join(__dirname, '..', 'assets', 'icon.png');

if (!fs.existsSync(manifestPath)) {
  console.error('AndroidManifest.xml not found at:', manifestPath);
  process.exit(1);
}

let manifest = fs.readFileSync(manifestPath, 'utf8');

const permissions = [
  '<uses-permission android:name="android.permission.INTERNET" />',
  '<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />',
  '<uses-permission android:name="android.permission.ACCESS_WIFI_STATE" />',
  '<uses-permission android:name="android.permission.RECORD_AUDIO" />',
  '<uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS" />',
  '<uses-permission android:name="android.permission.READ_MEDIA_IMAGES" />',
  '<uses-permission android:name="android.permission.READ_MEDIA_AUDIO" />',
  '<uses-permission android:name="android.permission.READ_MEDIA_VIDEO" />',
  '<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />',
  '<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="32" />',
];

const toInsert = permissions.filter((line) => {
  const match = line.match(/android:name="([^"]+)"/);
  return match && !manifest.includes(match[1]);
});

if (toInsert.length > 0) {
  manifest = manifest.replace(
    /<application\b/,
    toInsert.map((p) => '    ' + p).join('\n') + '\n\n    <application'
  );
}

if (!manifest.includes('android:usesCleartextTraffic')) {
  manifest = manifest.replace(
    /<application\b/,
    '<application\n        android:usesCleartextTraffic="true"'
  );
}

fs.writeFileSync(manifestPath, manifest, 'utf8');
console.log('Updated AndroidManifest.xml with permissions and cleartext traffic support.');

// Copy app icon into mipmap folders
if (fs.existsSync(iconSrc) && fs.existsSync(resDir)) {
  const entries = fs.readdirSync(resDir, { withFileTypes: true });
  for (const entry of entries) {
    if (entry.isDirectory() && entry.name.startsWith('mipmap-')) {
      const folder = path.join(resDir, entry.name);
      for (const target of ['ic_launcher.png', 'ic_launcher_round.png', 'ic_launcher_foreground.png']) {
        const dest = path.join(folder, target);
        if (fs.existsSync(dest)) {
          fs.copyFileSync(iconSrc, dest);
        }
      }
    }
  }
  console.log('Applied Pixel Beam Studio icon to Android mipmap directories.');
}
