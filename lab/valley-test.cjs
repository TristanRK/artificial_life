const { chromium } = require("playwright");
const assert = require("node:assert/strict");
(async () => {
  const b = await chromium.launch({ channel: "chrome", headless: true });
  try {
    const p = await b.newPage({ viewport: { width: 1320, height: 880 } });
    p.setDefaultTimeout(12000);
    const errors = [];
    p.on("pageerror", (e) => errors.push(String(e)));
    await p.goto(process.env.LAB_URL || "http://127.0.0.1:8740");
    await p.getByText("Soil & plants ↗").waitFor();
    await p.goto(p.url().split("#")[0] + "#valley");
    await p.reload();
    const click = (name) =>
      p.getByRole("button", { name, exact: true }).click();
    await click("Year end");
    await p.getByText("Year 1 · Day 365").waitFor();
    assert.equal(await p.locator(".vmap > div").count(), 288);
    assert.match(await p.locator(".vgrid table").innerText(), /158.4 g/);
    for (const layer of ["flow", "entry", "moisture", "drain", "occupancy"])
      await p.getByLabel("Map layer").selectOption(layer);
    await click("Run decade");
    await p.getByText("Year 10 · Day 365").waitFor({ timeout: 120000 });
    assert.equal(await p.locator(".vpanel:last-child tbody tr").count(), 10);
    assert.equal(
      await p
        .locator(".vgrid table tbody tr:nth-child(3) td:nth-child(2)")
        .innerText(),
      "6.9%",
    );
    await p.getByLabel("Soil scenario").selectOption("compact");
    await p.getByText("Year 1 · Day 0", { exact: true }).waitFor();
    await p.getByLabel("Map layer").selectOption("conductivity");
    await p.getByText("0.50×", { exact: true }).waitFor();
    await click("Run decade");
    await click("Pause");
    await click("Reset");
    await click("+1 day");
    await p.getByText("Year 1 · Day 1", { exact: true }).waitFor();
    await p.getByLabel("Soil scenario").selectOption("patch");
    await p.getByLabel("Experiment").selectOption("gap");
    await p.getByText("Moving seeds").waitFor();
    await click("Year end");
    await p.getByText("Year 1 · Day 365").waitFor({ timeout: 30000 });
    await click("+1 day");
    await p.getByText("Year 2 · Day 1", { exact: true }).waitFor();
    for (const layer of ["shallowState", "deepState"]) {
      await p.getByLabel("Map layer").selectOption(layer);
      await p.locator(".vmap").first().locator("div").nth(65).hover();
      assert.equal(await p.getByText("Absent", { exact: true }).count(), 3);
      assert.equal(await p.getByText(/Shoot 0 Reserve 0 Buds 0/).count(), 2);
    }
    const gap = p.getByRole("row").filter({ hasText: "Gap occupied" });
    assert.deepEqual(await gap.locator("td").allTextContents(), [
      "Gap occupied",
      "0 / 16",
      "0 / 16",
    ]);
    await click("Year end");
    await p.getByText("Year 2 · Day 365").waitFor({ timeout: 30000 });
    assert.equal(await gap.locator("td").last().innerText(), "0 / 16");
    assert.deepEqual(errors, []);
    console.log("Paired lab passed");
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
