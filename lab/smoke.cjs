const { chromium } = require("playwright");
const assert = require("node:assert/strict");
(async () => {
  const b = await chromium.launch({ channel: "chrome", headless: true });
  try {
    const p = await b.newPage({ viewport: { width: 1360, height: 960 } });
    p.setDefaultTimeout(8000);
    const errors = [];
    p.on("pageerror", (e) => errors.push(String(e)));
    p.on("console", (m) => {
      if (m.type() === "error") console.log(m.text());
    });
    const button = (name) => p.getByRole("button", { name, exact: true });
    const click = (name) => button(name).click();
    const ready = () =>
      p.waitForFunction(() => !document.querySelector("fieldset")?.disabled);
    await p.goto("http://127.0.0.1:8733");
    await p.getByText("Day 365", { exact: true }).first().waitFor();
    await p.screenshot({ path: "/private/tmp/landscape.png", fullPage: true });
    const scale = p.getByLabel("Colour scale");
    await scale.selectOption("Automatic");
    await click("Lock range");
    await p.getByLabel("Max", { exact: true }).fill("2");
    await click("Apply");
    await p.getByText(/outside the scale/).waitFor();
    await scale.selectOption("Logarithmic");
    await click("Set reference");
    await ready();
    await click("Since day 365");
    await p.getByText(/Nearly uniform/).waitFor();
    await p.getByLabel("Map layer").selectOption("0");
    await click("Start dry period");
    await ready();
    await p.getByText(/30 dry days/).waitFor();
    await click("End dry period");
    await ready();
    await click("Apply patch loss");
    await ready();
    await click("Branch");
    await p.getByText("Compare maps").waitFor();
    await click("Clear");
    await p.locator("canvas").click({ position: { x: 100, y: 100 } });
    await ready();
    const difference = () => p.getByText(/^Difference/).textContent();
    const saved = await difference();
    console.log("Cleared", saved);
    assert(!saved.includes(" 0.000"));
    await click("Compare maps");
    await click("Save");
    await p.getByText(/^Saved Day/).waitFor();
    await click("Drought");
    await ready();
    await click("+1d");
    await p.getByText("Day 366", { exact: true }).first().waitFor();
    await click("Last day");
    await p.getByText(/Orange loss/).waitFor();
    await click("Load");
    await p
      .getByRole("dialog")
      .getByRole("button", { name: /Day 365/ })
      .first()
      .click();
    await ready();
    assert.equal(await difference(), saved);
    await click("New world");
    await p.getByLabel("Random seed").fill("12");
    await click("Start day 0");
    await p.getByText("Seed 12").waitFor();
    await click("Play");
    await p.getByText("Day 1", { exact: true }).first().waitFor();
    await click("Pause");
    await ready();
    await p.getByLabel("Map layer").selectOption("2");
    await p.getByLabel("Infiltration feedback").click();
    await p.getByText("Fixed infiltration at 1/9 per day.").waitFor();
    await p.getByLabel("Rainfall", { exact: true }).press("ArrowRight");
    await ready();
    await p.getByText("1.15", { exact: false }).first().waitFor();
    await ready();
    await p.setViewportSize({ width: 390, height: 844 });
    assert(await p.evaluate(() => document.body.scrollWidth <= innerWidth));
    await p.screenshot({ path: "/private/tmp/landscape-mobile.png" });
    assert.deepEqual(errors, []);
    console.log("Browser checks passed");
  } finally {
    await b.close();
  }
})();
