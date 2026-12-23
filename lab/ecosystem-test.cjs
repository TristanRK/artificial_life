const { chromium } = require("playwright");
const assert = require("node:assert/strict");
(async () => {
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1360, height: 1000 },
    });
    const errors = [];
    let binary = false;
    page.on("websocket", (socket) =>
      socket.on("framereceived", (frame) => {
        if (Buffer.isBuffer(frame.payload)) binary = true;
      }),
    );
    page.setDefaultTimeout(10000);
    page.on("pageerror", (err) => errors.push(err.message));
    const button = (name) => page.getByRole("button", { name, exact: true });
    const click = (name) => button(name).click();
    const ready = () =>
      page.waitForFunction(
        () =>
          !document.querySelector(".eco-actions fieldset")?.disabled &&
          document.querySelector(".eco-actions fieldset"),
      );
    const hit = async (name) => {
      await click(name);
      await ready();
    };
    const maps = page.locator(".eco-map canvas");
    const totals = () =>
      page
        .locator(".eco-stats tbody tr")
        .first()
        .locator("td")
        .allTextContents();
    await page.goto(
      (process.env.LAB_URL || "http://127.0.0.1:8740") + "/#ecosystem",
    );
    await ready();
    await page.screenshot({ path: "/private/tmp/ecolab.png", fullPage: true });
    const initial = await totals();
    assert.equal(initial[1], initial[2]);
    const rect = await maps.first().boundingBox();
    const drag = async () => {
      await page.mouse.move(
        rect.x + rect.width * 0.36,
        rect.y + rect.height * 0.36,
      );
      await page.mouse.down();
      await page.mouse.move(
        rect.x + rect.width * 0.62,
        rect.y + rect.height * 0.62,
        { steps: 8 },
      );
      await page.mouse.up();
      await ready();
    };
    await click("Barrier");
    await drag();
    await button("Remove barrier").waitFor();
    await click("Clear");
    await drag();
    await page.getByText(/Cleared .* cells/).waitFor();
    const cleared = await totals();
    assert(+cleared[1] < +initial[1]);
    assert.equal(cleared[2], initial[2]);
    await hit("Start drought");
    await page.getByText("730 dry days left").waitFor();
    await page.getByLabel("Dispersal", { exact: true }).selectOption("seeds");
    await ready();
    await hit("Save pair");
    await page.getByText(/^Saved Day/).waitFor();
    await hit("+30d");
    const later = await totals();
    await page.getByText("700 dry days left").waitFor();
    await hit("Remove barrier");
    await hit("Resume rain");
    await hit("Restore");
    await page.getByText("Restored both landscapes").waitFor();
    assert.deepEqual(await totals(), cleared);
    await button("Remove barrier").waitFor();
    assert.equal(
      await page.getByLabel("Dispersal", { exact: true }).inputValue(),
      "seeds",
    );
    await hit("+30d");
    assert.deepEqual(await totals(), later);
    for (const k of [
      "composition",
      "reserve",
      "buds",
      "litter",
      "elevation",
      "soil",
      "upper",
      "lower",
      "water",
      "fast",
      "saver",
      "total",
    ])
      await page.getByLabel("Map layer").selectOption(k);
    await page.getByLabel("History metric").selectOption("Uptake");
    await click("Play");
    await page.waitForTimeout(550);
    await hit("Pause");
    await click("New world");
    await page.getByLabel("Grid", { exact: true }).selectOption("24");
    await page.getByLabel("Start", { exact: true }).selectOption("0");
    await hit("Create pair");
    await page.getByText(/Day 0 · Paired/).waitFor();
    await hit("+365d");
    await page.getByText(/Day 365 · Paired/).waitFor();
    page.once("dialog", (d) => d.accept());
    await hit("Replace control");
    await page.getByText(/Paired at day 365/).waitFor();
    await hit("Clear central 4 × 4");
    assert.equal(
      await page
        .locator(".eco-centre tbody tr")
        .first()
        .locator("td")
        .nth(1)
        .innerText(),
      "0",
    );
    await hit("Wet end");
    await page.getByText(/Day 545 · Paired/).waitFor();
    await page.setViewportSize({ width: 390, height: 844 });
    await page.screenshot({
      path: "/private/tmp/ecophone.png",
      fullPage: true,
    });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await click("New world");
    await page.getByLabel("Grid", { exact: true }).selectOption("48");
    await hit("Create pair");
    await page
      .getByText(/48 × 48/)
      .first()
      .waitFor();
    await hit("+365d");
    await hit("+365d");
    assert.equal((await totals())[1], (await totals())[2]);
    await page.setViewportSize({ width: 1360, height: 1000 });
    await page.reload();
    await ready();
    const markers = (side) =>
      page.locator(".eco-map").nth(side).locator(".eco-grazer-marker");
    const positions = () =>
      markers(0).evaluateAll((items) =>
        items.map((item) => item.getAttribute("style")),
      );
    await hit("Release grazers");
    assert.equal(await markers(0).count(), 4);
    assert.equal(await markers(1).count(), 0);
    assert(await button("Release grazers").isDisabled());
    const inspector = page.getByRole("region", { name: "Grazer inspection" });
    await markers(0).first().click();
    await inspector
      .getByText("Advance the simulation to record a feeding day.")
      .waitFor();
    assert.equal(
      await inspector.getByLabel("Inspect grazer").inputValue(),
      "0:1",
    );
    const start = await positions();
    await hit("Save pair");
    await hit("+30d");
    await page.getByText(/Day 150 · Paired/).waitFor();
    const advanced = await positions();
    const advancedTotals = await totals();
    const history = inspector.locator("tbody tr");
    assert.equal(await history.count(), 14);
    assert.equal(await history.first().locator("th").innerText(), "150");
    const recordedMeals = await history.allTextContents();
    assert.notDeepEqual(advanced, start);
    assert.notEqual(advancedTotals[1], advancedTotals[2]);
    await hit("Restore");
    assert.deepEqual(await positions(), start);
    assert.equal(await history.count(), 0);
    await hit("+30d");
    assert.deepEqual(await positions(), advanced);
    assert.deepEqual(await totals(), advancedTotals);
    assert.deepEqual(await history.allTextContents(), recordedMeals);
    await hit("Save pair");
    await hit("+1d");
    assert.equal(await history.first().locator("th").innerText(), "151");
    await hit("Restore");
    assert.deepEqual(await history.allTextContents(), recordedMeals);
    assert.equal(await markers(1).count(), 0);
    await page.reload();
    await ready();
    await page
      .getByRole("checkbox", { name: /Experimental starvation/ })
      .check();
    await page.getByRole("checkbox", { name: "Protect travel energy" }).check();
    await hit("Release grazers");
    await hit("+365d");
    assert.equal(await markers(0).count(), 0);
    assert.equal(
      await page.getByText(/Day .* · Grazer .* · starvation/).count(),
      4,
    );
    await hit("Save pair");
    const deathSave = await page.getByLabel("Checkpoint").inputValue();
    await page.reload();
    await ready();
    await page.getByLabel("Checkpoint").selectOption(deathSave);
    await hit("Restore");
    assert.equal(
      await page.getByText(/Day .* · Grazer .* · starvation/).count(),
      4,
    );
    await page.reload();
    await ready();
    await click("New world");
    await page.getByLabel("Grid", { exact: true }).selectOption("24");
    await hit("Create pair");
    await page.getByRole("checkbox", { name: "Experimental reproduction" }).check();
    await hit("Release grazers");
    await hit("+30d");
    await hit("+30d");
    await page.getByText("Experiment births (2)").waitFor();
    assert.equal(await markers(0).count(), 6);
    await page.getByLabel("Inspect grazer").selectOption("0:birth-1");
    await page.getByText(/Juvenile · .* kg body mass/).waitFor();
    assert.equal(await markers(1).count(), 0);
    await hit("Save pair");
    const birthPositions = await positions();
    await hit("+1d");
    await hit("Restore");
    assert.deepEqual(await positions(), birthPositions);
    await page.getByText("Experiment births (2)").waitFor();
    await page.reload();
    await ready();
    await page.getByLabel("Grazers to release").selectOption("16");
    await hit("Release grazers");
    await hit("+30d");
    const herd = await positions();
    assert.equal(herd.length, 16);
    assert.equal(new Set(herd).size, 16);
    const shared = page.locator(".eco-grazer-count").first();
    await shared.waitFor();
    const stacked = page.locator(".eco-map").nth(0).locator(".eco-grazer-marker");
    const stackedCount = await stacked.count();
    let sharedLabel = "";
    for (let i = 0; i < stackedCount; i++) {
      const label = await stacked.nth(i).getAttribute("aria-label");
      if (label && label.includes("in cell")) {
        sharedLabel = label;
        await stacked.nth(i).click();
        break;
      }
    }
    assert(sharedLabel, "Expected a shared-cell grazer marker");
    const chosen = sharedLabel.match(/grazer ([^·]+)/)[1].trim();
    assert.equal(
      await page.getByLabel("Inspect grazer").inputValue(),
      "0:" + chosen,
    );
    await inspector.getByText(/Row \d+ · Column \d+/).waitFor();
    assert(binary, "Expected a binary ecosystem frame");
    assert.deepEqual(errors, []);
    console.log("Ecosystem browser checks passed", initial, cleared, later);
  } finally {
    await browser.close();
  }
})().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
