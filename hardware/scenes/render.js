// Render the front-page scenes to docs/images. From the repository root:
//   python3 -m http.server 8765 --directory hardware &
//   node hardware/scenes/render.js
const { chromium } = require("playwright");
const path = require("path");

const SCENES = (process.argv[2] ?? "hall,workcell,glasshouse,doorstep").split(",");
const OUT = process.argv[3] ?? path.join(__dirname, "..", "..", "docs", "images");
const EXTRA = process.argv[4] ?? ""; // e.g. "&from=0,-8,6&at=0,2,1" to try a camera

(async () => {
  const browser = await chromium.launch({
    args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
  });
  for (const name of SCENES) {
    const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
    page.on("pageerror", (error) => console.error(name, error.message));
    await page.goto(`http://localhost:8765/scenes/scene.html?scene=${name}${EXTRA}`);
    await page.waitForFunction(() => document.title === "ready", null, { timeout: 300000 });
    await page.waitForTimeout(500);
    const file = path.join(OUT, `scene-${name}.jpg`);
    await page.screenshot({ path: file, type: "jpeg", quality: 88, timeout: 180000 });
    await page.close();
    console.log("wrote", file);
  }
  await browser.close();
})();
