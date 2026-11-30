// Local Codex launcher: credentials never appear in the command or MCP output.
const { existsSync } = require('node:fs');
const { join } = require('node:path');
const { spawn } = require('node:child_process');

const secretFile = join(__dirname, '.env.testsprite');
if (existsSync(secretFile)) process.loadEnvFile(secretFile);
const apiKey = process.env.TESTSPRITE_API_KEY?.trim();

if (!apiKey) {
  console.error('TestSprite: guarda TESTSPRITE_API_KEY en .codex/.env.testsprite y reinicia el servidor MCP en Codex.');
  process.exit(2);
}

const child = spawn(
  process.env.ComSpec || 'C:\\Windows\\System32\\cmd.exe',
  ['/d', '/s', '/c', 'npx.cmd -y @testsprite/testsprite-mcp@latest'],
  {
    cwd: join(__dirname, '..'),
    env: { ...process.env, API_KEY: apiKey },
    stdio: 'inherit',
    windowsHide: true,
  },
);

child.on('error', () => {
  console.error('TestSprite: no se pudo iniciar npx. Comprueba Node.js y la conexión a Internet.');
  process.exitCode = 1;
});
child.on('exit', (code) => { process.exitCode = code ?? 1; });
