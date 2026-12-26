// Les « mains » de la personne : lit des actions JSON sur stdin et les joue dans la page visible.
const { chromium } = require(__dirname + "/node_modules/playwright-core");
const lines = require("readline").createInterface({ input: process.stdin });

const queue = lines[Symbol.asyncIterator](); // créée tout de suite : rien n'est perdu pendant la connexion

(async () => {
  const browser = await chromium.connectOverCDP("http://127.0.0.1:9222");
  for await (const line of queue) {
    try {
      const a = JSON.parse(line);
      const pages = browser.contexts()[0].pages();
      let page = pages[pages.length - 1];
      for (const p of pages) if (await p.evaluate(() => document.visibilityState === "visible")) page = p;
      if (a.type === "click") await page.mouse.click(a.x, a.y);
      else if (a.type === "scroll") { await page.mouse.move(a.x, a.y); await page.mouse.wheel(0, a.dy); }
      else if (a.type === "text") await page.keyboard.insertText(a.text);
      else if (a.type === "key") await page.keyboard.press(a.key);
    } catch (e) {
      console.error("prise en main :", e.message.split("\n")[0]); // jamais le contenu tapé
    }
  }
  process.exit(0);
})();
