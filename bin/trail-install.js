#!/usr/bin/env node

const path = require("node:path");
const { spawnSync } = require("node:child_process");

const installer = path.resolve(__dirname, "../scripts/trail_install.py");
const candidates = process.env.PYTHON ? [process.env.PYTHON] :
  process.platform === "win32" ? ["py", "python", "python3"] : ["python3", "python", "py"];
for (const python of candidates) {
  const result = spawnSync(python, [installer, ...process.argv.slice(2)], {
    stdio: "inherit",
  });
  if (result.error && result.error.code === "ENOENT" && !process.env.PYTHON) continue;
  if (result.error) {
    console.error(`trail-install: ${python} を起動できません: ${result.error.message}`);
    process.exit(127);
  }
  process.exit(result.status === null ? 1 : result.status);
}
console.error("trail-install: Python が見つかりません。PYTHON に実行ファイルを指定してください。");
process.exit(127);
