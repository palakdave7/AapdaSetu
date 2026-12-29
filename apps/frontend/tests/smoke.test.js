const test = require("node:test");
const assert = require("node:assert/strict");

test("frontend package has a build and test entry point", () => {
  const pkg = require("../package.json");
  assert.equal(typeof pkg.scripts.build, "string");
  assert.equal(typeof pkg.scripts.test, "string");
});
