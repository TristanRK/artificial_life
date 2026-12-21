const { chromium } = require("playwright");
const assert = require("node:assert/strict");
(async () => {
  const b = await chromium.launch({ channel: "chrome", headless: true });
  try {
    const p = await b.newPage({ viewport: { width: 1360, height: 960 } });
    const errors = [];
    p.on("pageerror", (e) => errors.push(String(e)));
    p.setDefaultTimeout(7500);
    const button = (name) => p.getByRole("button", { name, exact: true });
    const click = (name) => button(name).click();
    const ready = () =>
      p.waitForFunction(
        () => document.querySelector("fieldset")?.disabled === false,
      );
    await p.goto("http://127.0.0.1:8740/#water");
    await ready();
    await p.screenshot({ path: "/private/tmp/h02.png", fullPage: true });
    await click("Branch");
    await p.getByText("Compare surface").waitFor();
    const layer = p.getByLabel("Water layer");
    for (const tool of ["Raise", "Carve", "Clay", "Add water"]) {
      await click(tool);
      await p.locator("canvas").click({ position: { x: 220, y: 180 } });
      await ready();
    }
    await click("Compare surface");
    assert.equal(await layer.inputValue(), "10");
    await click("Storm +40 mm");
    await ready();
    await p.getByText("Day 2", { exact: true }).first().waitFor();
    await click("Save");
    const notice = p.getByText(/^Saved Day/);
    await notice.waitFor();
    const save = (await notice.textContent()).slice(6);
    console.log(save);
    await click("New");
    await p
      .getByRole("dialog")
      .getByRole("combobox")
      .first()
      .selectOption("basin");
    await click("Create catchment");
    await ready();
    await p.getByText("Day 0", { exact: true }).first().waitFor();
    assert.equal(await p.getByLabel("Boundary").inputValue(), "closed");
    await p.getByLabel("Rain schedule").selectOption("intense");
    await ready();
    await click("+10d");
    await ready();
    await p.getByText("Day 10", { exact: true }).first().waitFor();
    await click("Load");
    await click(save);
    await ready();
    await p.getByText("Day 2", { exact: true }).first().waitFor();
    await click("Play");
    await p.waitForFunction(
      () =>
        Number(document.querySelector(".title b").textContent.split(" ")[1]) >
        2,
    );
    await click("Pause");
    await ready();
    for (let i = 0; i < 11; i++) await layer.selectOption(String(i));
    await p.setViewportSize({ width: 390, height: 844 });
    await p.screenshot({ path: "/private/tmp/h02mobile.png" });
    assert(await p.evaluate(() => document.body.scrollWidth <= innerWidth));
    await p.getByLabel("Rain schedule").selectOption("seasonal");
    await ready();
    await click("Apply climate");
    await ready();
    await click("Start drought");
    await click("End drought");
    await ready();
    await p.screenshot({ path: "/private/tmp/h03.png", fullPage: true });
    assert(await p.evaluate(() => document.body.scrollWidth <= innerWidth));
    await p.setViewportSize({ width: 1360, height: 960 });
    await click("New");
    await click("Create catchment");
    await ready();
    await p.getByLabel("Weather CSV").setInputFiles({
      name: "weather.csv",
      mimeType: "text/csv",
      buffer: Buffer.from(
        [
          "day,rain_mm,demand_mm,temp_c",
          ...Array.from({ length: 365 }, (_, i) => [i + 1, 1, 3, 22].join(",")),
        ].join("\n"),
      ),
    });
    await button("Export weather CSV").waitFor();
    await click("Plant both groups");
    await ready();
    assert.equal(await layer.inputValue(), "11");
    await click("Branch");
    await ready();
    await click("Start drought");
    await ready();
    await click("+10d");
    await ready();
    await click("Compare shoots");
    assert.equal(await layer.inputValue(), "17");
    for (let i = 11; i <= 17; i++) await layer.selectOption(String(i));
    await p.screenshot({ path: "/private/tmp/h04.png", fullPage: true });
    await click("+1 year");
    await p
      .getByText("Day 375", { exact: true })
      .first()
      .waitFor({ timeout: 60000 });
    assert.deepEqual(errors, []);
    console.log("Water workspace passed");
  } finally {
    await b.close();
  }
})();
