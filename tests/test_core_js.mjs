import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const core = require("../doxtr_html_layout_core/static/doxtr-core.js");

function makeEvent(overrides = {}) {
  return {
    key: "t",
    ctrlKey: false,
    metaKey: false,
    altKey: false,
    shiftKey: false,
    repeat: false,
    defaultPrevented: false,
    isComposing: false,
    keyCode: 84,
    target: { tagName: "BODY", isContentEditable: false },
    ...overrides,
  };
}

function makeDoc({ openDialog = false, openXlink = false } = {}) {
  return {
    querySelector(sel) {
      if (sel === "dialog[open]") return openDialog ? {} : null;
      if (sel === ".xlink-is-overlay.show") return openXlink ? {} : null;
      return null;
    },
  };
}

test("isThemeToggleShortcut triggers on configured key and ignores inputs/modifiers/modals", () => {
  const cleanDoc = makeDoc();

  assert.equal(core.isThemeToggleShortcut(makeEvent({ key: "t" }), "t", cleanDoc), true);
  assert.equal(core.isThemeToggleShortcut(makeEvent({ key: "T", shiftKey: true }), "t", cleanDoc), true);
  assert.equal(core.isThemeToggleShortcut(makeEvent({ key: "d" }), "d", cleanDoc), true);
  assert.equal(core.isThemeToggleShortcut(makeEvent({ key: "t" }), "", cleanDoc), false);

  // Modifier keys and repeats ignored
  assert.equal(core.isThemeToggleShortcut(makeEvent({ ctrlKey: true }), "t", cleanDoc), false);
  assert.equal(core.isThemeToggleShortcut(makeEvent({ metaKey: true }), "t", cleanDoc), false);
  assert.equal(core.isThemeToggleShortcut(makeEvent({ altKey: true }), "t", cleanDoc), false);
  assert.equal(core.isThemeToggleShortcut(makeEvent({ repeat: true }), "t", cleanDoc), false);
  assert.equal(core.isThemeToggleShortcut(makeEvent({ isComposing: true }), "t", cleanDoc), false);
  assert.equal(core.isThemeToggleShortcut(makeEvent({ defaultPrevented: true }), "t", cleanDoc), false);

  // Editable targets ignored
  for (const tagName of ["INPUT", "TEXTAREA", "SELECT"]) {
    assert.equal(
      core.isThemeToggleShortcut(makeEvent({ target: { tagName } }), "t", cleanDoc),
      false,
    );
  }
  assert.equal(
    core.isThemeToggleShortcut(makeEvent({ target: { tagName: "DIV", isContentEditable: true } }), "t", cleanDoc),
    false,
  );

  // Open search/xlink modals suppress single-key toggle
  assert.equal(core.isThemeToggleShortcut(makeEvent(), "t", makeDoc({ openDialog: true })), false);
  assert.equal(core.isThemeToggleShortcut(makeEvent(), "t", makeDoc({ openXlink: true })), false);
});
