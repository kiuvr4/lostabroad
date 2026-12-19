// Adds the microphone permission, lets the app find the phone's speech and voice
// services, copies the small notification icon, allows saving pictures on old
// Android versions, and gives every build a higher version number so updates
// install over the old app.
import { readFileSync, writeFileSync, mkdirSync, copyFileSync, readdirSync } from 'node:fs';

const manifestPath = 'android/app/src/main/AndroidManifest.xml';
let m = readFileSync(manifestPath, 'utf8');

if (!m.includes('android.permission.RECORD_AUDIO')) {
  m = m.replace(
    '<application',
    '<uses-permission android:name="android.permission.RECORD_AUDIO" />\n\n    <application'
  );
}
if (!m.includes('android.speech.RecognitionService')) {
  m = m.replace(
    '<application',
    `<queries>
        <intent><action android:name="android.speech.RecognitionService" /></intent>
        <intent><action android:name="android.intent.action.TTS_SERVICE" /></intent>
    </queries>

    <application`
  );
}
if (!m.includes('android.permission.WRITE_EXTERNAL_STORAGE')) {
  m = m.replace(
    '<application',
    '<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" android:maxSdkVersion="29" />\n    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />\n\n    <application'
  );
}
writeFileSync(manifestPath, m);

// small white "Hi" icon shown in the status bar for the daily reminder
for (const dir of readdirSync('assets/notification')) {
  const out = `android/app/src/main/res/${dir}`;
  mkdirSync(out, { recursive: true });
  copyFileSync(`assets/notification/${dir}/ic_stat_la.png`, `${out}/ic_stat_la.png`);
}

// full-bleed legacy launcher icons (capacitor-assets adds a border to these)
for (const dir of readdirSync('assets/launcher')) {
  const out = `android/app/src/main/res/${dir}`;
  mkdirSync(out, { recursive: true });
  for (const f of ['ic_launcher.png', 'ic_launcher_round.png']) copyFileSync(`assets/launcher/${dir}/${f}`, `${out}/${f}`);
}

const run = parseInt(process.env.GITHUB_RUN_NUMBER || '1', 10);
const gradlePath = 'android/app/build.gradle';
let g = readFileSync(gradlePath, 'utf8');
g = g.replace(/versionCode\s+\d+/, `versionCode ${run}`);
g = g.replace(/versionName\s+"[^"]*"/, `versionName "1.0.${run}"`);
writeFileSync(gradlePath, g);

console.log(`android patched (version 1.0.${run})`);
