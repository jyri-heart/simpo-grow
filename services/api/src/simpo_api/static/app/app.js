// Resident app: credit balance, today's menu, ordering and order tracking.

const TOKEN_KEY = "simpo.token";
const REFRESH_MS = 3000;
const MAX_QUANTITY = 20;
const STEPS = [
  ["placed", "Placed"],
  ["preparing", "Preparing"],
  ["out_for_delivery", "On its way"],
  ["delivered", "Delivered"],
];

const $ = (id) => document.getElementById(id);
const state = { token: null, me: null, menu: [], orders: [], cart: new Map(), orderKey: null, busy: false };

function el(tag, attrs = {}, text) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text != null) node.textContent = text;
  return node;
}

function remember(token) {
  state.token = token;
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    else localStorage.removeItem(TOKEN_KEY);
  } catch {
    // Private browsing: stay signed in for this page view only.
  }
}

function recall() {
  const fromLink = new URLSearchParams(location.hash.slice(1)).get("token");
  if (fromLink) {
    history.replaceState(null, "", location.pathname); // keep the code out of the address bar
    remember(fromLink);
    return;
  }
  try {
    state.token = localStorage.getItem(TOKEN_KEY);
  } catch {
    state.token = null;
  }
}

class ApiError extends Error {}

async function api(path, options = {}) {
  const response = await fetch(`/api${path}`, {
    ...options,
    headers: { Authorization: `Bearer ${state.token}`, "Content-Type": "application/json" },
  });
  if (response.status === 401) {
    signOut("That access code is not valid.");
    throw new ApiError("Signed out");
  }
  const body = await response.json();
  if (!response.ok) {
    throw new ApiError(typeof body.detail === "string" ? body.detail : "Something went wrong. Please try again.");
  }
  return body;
}

function signOut(message) {
  remember(null);
  state.me = null;
  state.cart.clear();
  $("app").hidden = true;
  $("cart").hidden = true;
  $("sign-in").hidden = false;
  $("sign-in-error").hidden = !message;
  $("sign-in-error").textContent = message ?? "";
}

// ---- rendering

function renderBalance() {
  const { me } = state;
  $("balance-title").textContent = `${me.name}'s meal credits`;
  $("balance").textContent = me.balance.toLocaleString("en");
  const full = me.balance_cap != null && me.balance >= me.balance_cap;
  $("allowance").textContent = full
    ? "Your credits are full. Order a meal and they will start topping up again."
    : me.balance_cap != null
      ? `+${me.allowance_per_day} credits every day, up to ${me.balance_cap}.`
      : `+${me.allowance_per_day} credits every day, added automatically.`;
}

function cartTotals() {
  let count = 0;
  let total = 0;
  for (const item of state.menu) {
    const quantity = state.cart.get(item.id) ?? 0;
    count += quantity;
    total += quantity * item.price;
  }
  return { count, total };
}

function waitFor(credits, perDay) {
  const hours = (credits / perDay) * 24;
  if (hours < 1) return `${Math.max(1, Math.ceil(hours * 60))} minutes`;
  if (hours < 48) return `${Math.ceil(hours)} hours`;
  return `${Math.ceil(hours / 24)} days`;
}

function renderMenu() {
  // Drop cart entries the kitchen can no longer cover.
  for (const item of state.menu) {
    const wanted = state.cart.get(item.id) ?? 0;
    if (wanted > item.available) {
      if (item.available) state.cart.set(item.id, item.available);
      else state.cart.delete(item.id);
    }
  }
  $("menu").replaceChildren(
    ...state.menu.map((item) => {
      const quantity = state.cart.get(item.id) ?? 0;
      const li = el("li", { class: "card item", "data-sold-out": item.available === 0 });
      const price = el("p", { class: "price" }, `${item.price} credits`);
      if (item.available > 0 && item.available <= 5) {
        price.append(el("span", { class: "left" }, ` · ${item.available} left`));
      }
      li.append(el("h3", {}, item.name), el("p", { class: "desc" }, item.description), price);
      if (item.available === 0) {
        li.append(el("p", { class: "sold-out" }, "Sold out"));
        return li;
      }
      const stepper = el("div", { class: "stepper" });
      const less = el("button", { type: "button", "aria-label": `Remove one ${item.name}` }, "−");
      const more = el("button", { type: "button", "aria-label": `Add one ${item.name}` }, "+");
      less.disabled = quantity === 0;
      more.disabled = quantity >= Math.min(item.available, MAX_QUANTITY);
      less.addEventListener("click", () => setQuantity(item.id, quantity - 1));
      more.addEventListener("click", () => setQuantity(item.id, quantity + 1));
      stepper.append(less, el("output", { "aria-label": `${item.name} in your order` }, String(quantity)), more);
      li.append(stepper);
      return li;
    }),
  );
  renderCart();
}

function setQuantity(itemId, quantity) {
  if (quantity > 0) state.cart.set(itemId, quantity);
  else state.cart.delete(itemId);
  state.orderKey ??= crypto.randomUUID();
  $("cart-message").hidden = true;
  renderMenu();
}

function renderCart() {
  const { count, total } = cartTotals();
  $("cart").hidden = count === 0 || !state.me;
  if (count === 0 || !state.me) return;
  const summary = el("p", { id: "cart-summary" }, `${count} ${count === 1 ? "item" : "items"} · ${total} credits`);
  const missing = total - state.me.balance;
  if (missing > 0) {
    summary.append(
      el("small", {}, `You need ${missing} more credits. They arrive in about ${waitFor(missing, state.me.allowance_per_day)}.`),
    );
  } else {
    summary.append(el("small", {}, `${state.me.balance - total} credits left after this order`));
  }
  $("cart-summary").replaceWith(summary);
  $("place-order").disabled = missing > 0 || state.busy;
}

function renderOrders() {
  $("orders-section").hidden = state.orders.length === 0;
  $("orders").replaceChildren(
    ...state.orders.map((order) => {
      const li = el("li", { class: "card order" });
      const head = el("div", { class: "order-head" });
      const placedAt = new Date(order.created_at * 1000);
      head.append(
        el("h3", {}, `Order at ${placedAt.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`),
        el("span", {}, `${order.total} credits`),
      );
      const lines = order.lines.map((line) => `${line.quantity} × ${line.name}`).join(", ");
      li.append(head, el("p", { class: "lines" }, lines));

      if (order.status === "cancelled") {
        li.append(el("p", { class: "note" }, "Cancelled. Your credits were returned."));
        return li;
      }
      const current = STEPS.findIndex(([status]) => status === order.status);
      const steps = el("ol", { class: "steps", "aria-label": `Status: ${STEPS[current][1]}` });
      STEPS.forEach(([, label], i) => {
        const step = el("li", { "data-state": i < current ? "done" : i === current ? "current" : "todo" }, label);
        if (i === current) step.setAttribute("aria-current", "step");
        steps.append(step);
      });
      li.append(steps);
      if (order.status === "placed") {
        const foot = el("div", { class: "foot" });
        const cancel = el("button", { type: "button", class: "quiet" }, "Cancel order");
        cancel.addEventListener("click", () => cancelOrder(order.id, cancel));
        foot.append(el("p", { class: "note" }, "You can cancel until the kitchen starts."), cancel);
        li.append(foot);
      }
      return li;
    }),
  );
}

// ---- actions

async function placeOrder() {
  state.busy = true;
  renderCart();
  try {
    await api("/orders", {
      method: "POST",
      body: JSON.stringify({ items: Object.fromEntries(state.cart), idempotency_key: state.orderKey }),
    });
    state.cart.clear();
    state.orderKey = null;
    $("cart-message").hidden = true;
    window.scrollTo({ top: 0, behavior: "smooth" });
  } catch (error) {
    // The key is kept, so pressing Order again after a network failure cannot charge twice.
    $("cart-message").textContent =
      error instanceof ApiError ? error.message : "Could not reach the kitchen. Please try again.";
    $("cart-message").hidden = false;
    if (error instanceof ApiError) state.orderKey = crypto.randomUUID();
  } finally {
    state.busy = false;
    await refresh();
  }
}

async function cancelOrder(orderId, button) {
  button.disabled = true;
  try {
    await api(`/orders/${orderId}/cancel`, { method: "POST" });
  } catch (error) {
    if (error instanceof ApiError) alert(error.message);
  }
  await refresh();
}

async function refresh() {
  if (!state.token) return;
  try {
    const [me, menu, orders] = await Promise.all([api("/me"), api("/menu"), api("/orders")]);
    Object.assign(state, { me, menu, orders });
  } catch {
    return; // signed out, or offline: keep showing what we have and try again next tick
  }
  $("sign-in").hidden = true;
  $("app").hidden = false;
  renderBalance();
  renderOrders();
  renderMenu();
}

$("sign-in-form").addEventListener("submit", (event) => {
  event.preventDefault();
  remember($("code").value.trim());
  $("code").value = "";
  refresh();
});
$("sign-out").addEventListener("click", () => signOut());
$("place-order").addEventListener("click", placeOrder);

function start() {
  recall();
  if (state.token) refresh();
  else signOut();
}
// A sign-in link opened in a tab that already shows the app only changes the hash.
addEventListener("hashchange", () => {
  if (location.hash.includes("token=")) start();
});
start();
setInterval(refresh, REFRESH_MS);
