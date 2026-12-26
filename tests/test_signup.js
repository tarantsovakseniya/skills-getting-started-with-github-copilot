const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

class Element {
  constructor() {
    this.children = [];
    this.listeners = {};
    this.value = "";
    this.classList = { add() {} };
  }

  set innerHTML(value) {
    this.html = value;
    this.children = [];
  }

  get innerHTML() {
    return this.html ?? (this.textContent || "")
      .replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
  }

  appendChild(child) {
    this.children.push(child);
  }

  append(...children) {
    this.children.push(...children);
  }

  querySelector(selector) {
    if (selector === ".participants-list") {
      if (!this.participantsList) {
        this.participantsList = new Element();
      }
      return this.participantsList;
    }
    throw new Error(`Unexpected selector: ${selector}`);
  }

  setAttribute() {}

  addEventListener(event, listener) {
    this.listeners[event] = listener;
  }
}

test("signup refreshes the card with fresh participants and availability", async () => {
  const elements = Object.fromEntries(
    ["activities-list", "activity", "signup-form", "message", "email"]
      .map((id) => [id, new Element()])
  );
  elements["signup-form"].reset = () => {
    elements.activity.value = "";
    elements.email.value = "";
  };
  const activity = {
    description: "Test activity",
    schedule: "Fridays",
    max_participants: 2,
    participants: ["existing@example.com"],
  };
  const cachedActivities = JSON.stringify({ "Test Club": activity });
  let ready;
  const document = {
    addEventListener: (_, listener) => { ready = listener; },
    getElementById: (id) => elements[id],
    createElement: () => new Element(),
  };
  const fetch = async (url, options = {}) => {
    if (url === "/activities") {
      const body = options.cache === "no-store"
        ? JSON.stringify({ "Test Club": activity })
        : cachedActivities;
      return { ok: true, json: async () => JSON.parse(body) };
    }
    assert.equal(options.method, "POST");
    activity.participants.push("new@example.com");
    return { ok: true, json: async () => ({ message: "Signed up" }) };
  };
  const source = fs.readFileSync(path.join(__dirname, "../src/static/app.js"), "utf8");
  vm.runInNewContext(source, {
    document, fetch, console, setTimeout: () => 1, clearTimeout() {},
  });
  ready();
  await new Promise(setImmediate);
  elements.activity.value = "Test Club";
  elements.email.value = "new@example.com";
  await elements["signup-form"].listeners.submit({ preventDefault() {} });

  const card = elements["activities-list"].children[0];
  assert.match(card.innerHTML, /Availability:<\/strong> 0 spots left/);
  const participantNames = card.querySelector(".participants-list").children
    .map((item) => item.children[0].textContent);
  assert.deepEqual(participantNames, ["existing@example.com", "new@example.com"]);
});
