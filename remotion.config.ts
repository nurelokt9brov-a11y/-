import { Config } from "@remotion/cli/config";
import fs from "node:fs";
import path from "node:path";

// Cloud sessions have no access to Remotion's browser download host, but ship a
// Chromium headless shell under /opt/pw-browsers. Use it when it exists.
const root = "/opt/pw-browsers";
if (fs.existsSync(root)) {
  const shell = fs
    .readdirSync(root)
    .filter((d) => d.startsWith("chromium_headless_shell-"))
    .map((d) => path.join(root, d, "chrome-headless-shell-linux64", "chrome-headless-shell"))
    .find((p) => fs.existsSync(p));
  if (shell) {
    Config.setBrowserExecutable(shell);
  }
}
