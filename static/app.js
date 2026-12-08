const bannerEl = document.getElementById("banner");
const statPendingEl = document.getElementById("stat-pending");
const statNextEl = document.getElementById("stat-next");
const statNextSubEl = document.getElementById("stat-next-sub");
const statDispatchedEl = document.getElementById("stat-dispatched");
const queueChainEl = document.getElementById("queue-chain");
const pendingTbodyEl = document.getElementById("pending-tbody");
const pendingBadgeEl = document.getElementById("pending-badge");
const dispatchedListEl = document.getElementById("dispatched-list");
const dispatchedBadgeEl = document.getElementById("dispatched-badge");

const addFormEl = document.getElementById("add-order-form");
const formErrorEl = document.getElementById("form-error");
const clearFormBtn = document.getElementById("clear-form-btn");
const dispatchBtn = document.getElementById("dispatch-btn");
const seedBtn = document.getElementById("seed-btn");

const searchFormEl = document.getElementById("search-form");
const searchInputEl = document.getElementById("search-order-id");
const clearSearchBtn = document.getElementById("clear-search-btn");
const searchResultEl = document.getElementById("search-result");

let highlightedOrderId = null;

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function showBanner(message, type = "info") {
  bannerEl.textContent = message;
  bannerEl.className = `banner ${type}`;
}

function showFormError(message) {
  if (!message) {
    formErrorEl.classList.add("hidden");
    formErrorEl.textContent = "";
    return;
  }
  formErrorEl.textContent = message;
  formErrorEl.classList.remove("hidden");
}

function renderState(state) {
  statPendingEl.textContent = state.total_pending;
  statDispatchedEl.textContent = state.total_dispatched;
  pendingBadgeEl.textContent = `${state.total_pending} pending`;
  dispatchedBadgeEl.textContent = `${state.total_dispatched} dispatched`;
  dispatchBtn.disabled = state.total_pending === 0;

  if (state.next_order) {
    statNextEl.textContent = `#${state.next_order.order_id} - ${state.next_order.customer_name}`;
    statNextSubEl.textContent = state.next_order.food_description;
  } else {
    statNextEl.textContent = "Queue Empty";
    statNextSubEl.textContent = "Add an order to populate the front pointer";
  }

  renderQueueChain(state.pending);
  renderPendingTable(state.pending);
  renderDispatchedHistory(state.dispatched);
}

function renderQueueChain(pending) {
  if (pending.length === 0) {
    queueChainEl.innerHTML =
      '<div class="empty-chain"><code>front = None</code> &nbsp;|&nbsp; <code>rear = None</code> &mdash; Queue is empty.</div>';
    return;
  }

  const parts = [];
  pending.forEach((order, index) => {
    const isFront = index === 0;
    const isRear = index === pending.length - 1;
    const isHighlighted = highlightedOrderId === order.order_id;

    const tags = [`<span class="node-tag node-tag-pos">#${order.position}</span>`];
    if (isFront) {
      tags.push('<span class="node-tag node-tag-front">FRONT</span>');
    }
    if (isRear) {
      tags.push('<span class="node-tag">REAR</span>');
    }

    parts.push(`
      <div class="queue-node ${isFront ? "is-front" : ""} ${isHighlighted ? "is-highlighted" : ""}">
        <div class="node-tags">${tags.join("")}</div>
        <div class="node-id">Order #${escapeHtml(order.order_id)}</div>
        <div class="node-name" title="${escapeHtml(order.customer_name)}">${escapeHtml(order.customer_name)}</div>
      </div>
      <span class="node-arrow" aria-hidden="true">-&gt;</span>
    `);
  });
  parts.push('<span class="node-null">None</span>');
  queueChainEl.innerHTML = parts.join("");
}

function renderPendingTable(pending) {
  if (pending.length === 0) {
    pendingTbodyEl.innerHTML =
      '<tr><td colspan="7" class="empty-cell">No pending orders in the queue.</td></tr>';
    return;
  }

  pendingTbodyEl.innerHTML = pending
    .map((order) => {
      const isHighlighted = highlightedOrderId === order.order_id;
      return `
        <tr class="${isHighlighted ? "row-highlighted" : ""}">
          <td><strong>${escapeHtml(order.position)}</strong></td>
          <td><strong>#${escapeHtml(order.order_id)}</strong></td>
          <td>${escapeHtml(order.customer_name)}</td>
          <td>${escapeHtml(order.food_description)}</td>
          <td>${escapeHtml(order.delivery_address)}</td>
          <td>${escapeHtml(order.placed_at)}</td>
          <td><span class="status-badge status-pending">${escapeHtml(order.status)}</span></td>
        </tr>
      `;
    })
    .join("");
}

function renderDispatchedHistory(dispatched) {
  if (dispatched.length === 0) {
    dispatchedListEl.innerHTML =
      '<p class="empty-muted">No orders have been dispatched yet.</p>';
    return;
  }

  dispatchedListEl.innerHTML = dispatched
    .map(
      (order) => `
      <div class="dispatched-item">
        <div>
          <strong>#${escapeHtml(order.order_id)} &mdash; ${escapeHtml(order.customer_name)}</strong>
          <div class="dispatched-meta">
            ${escapeHtml(order.food_description)} &bull; ${escapeHtml(order.delivery_address)}
          </div>
        </div>
        <span class="status-badge status-dispatched">${escapeHtml(order.status)}</span>
      </div>
    `
    )
    .join("");
}

async function fetchQueueState() {
  const response = await fetch("/api/queue");
  const data = await response.json();
  renderState(data);
}

addFormEl.addEventListener("submit", async (event) => {
  event.preventDefault();
  showFormError("");

  const formData = new FormData(addFormEl);
  const payload = {
    order_id: formData.get("order_id") || "",
    customer_name: formData.get("customer_name") || "",
    food_description: formData.get("food_description") || "",
    delivery_address: formData.get("delivery_address") || "",
  };

  const response = await fetch("/api/orders", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json();

  if (!response.ok) {
    showFormError(data.error || "Could not add order.");
    return;
  }

  highlightedOrderId = data.order.order_id;
  renderState(data.state);
  addFormEl.reset();
  showBanner(data.message, "success");
});

clearFormBtn.addEventListener("click", () => {
  addFormEl.reset();
  showFormError("");
});

dispatchBtn.addEventListener("click", async () => {
  const response = await fetch("/api/dispatch", { method: "POST" });
  const data = await response.json();

  if (!response.ok) {
    showBanner(data.error || "Unable to dispatch order.", "info");
    if (data.state) {
      renderState(data.state);
    }
    return;
  }

  if (highlightedOrderId === data.order.order_id) {
    highlightedOrderId = null;
  }
  renderState(data.state);
  showBanner(
    `${data.message} (${data.order.customer_name} — ${data.order.food_description})`,
    "success"
  );
});

searchFormEl.addEventListener("submit", async (event) => {
  event.preventDefault();
  const orderId = searchInputEl.value.trim();

  const response = await fetch(
    `/api/orders/search?order_id=${encodeURIComponent(orderId)}`
  );
  const data = await response.json();

  if (!response.ok || !data.found) {
    highlightedOrderId = null;
    searchResultEl.className = "search-result not-found";
    searchResultEl.textContent = data.error || "Order not found.";
    await fetchQueueState();
    return;
  }

  highlightedOrderId = data.order.order_id;
  searchResultEl.className = "search-result found";
  searchResultEl.innerHTML = `
    <strong>${escapeHtml(data.message)}</strong><br />
    Customer: ${escapeHtml(data.order.customer_name)} &bull;
    Food: ${escapeHtml(data.order.food_description)} &bull;
    Address: ${escapeHtml(data.order.delivery_address)}
  `;
  await fetchQueueState();
});

clearSearchBtn.addEventListener("click", async () => {
  searchInputEl.value = "";
  highlightedOrderId = null;
  searchResultEl.className = "search-result hidden";
  searchResultEl.textContent = "";
  await fetchQueueState();
});

seedBtn.addEventListener("click", async () => {
  const samples = [
    {
      order_id: 101,
      customer_name: "Aarav Sharma",
      food_description: "2x Paneer Wrap, 1x Masala Chai",
      delivery_address: "12 MG Road, Pune",
    },
    {
      order_id: 102,
      customer_name: "Diya Patel",
      food_description: "1x Chicken Biryani",
      delivery_address: "45 Park Street, Kolkata",
    },
    {
      order_id: 103,
      customer_name: "Rohan Mehta",
      food_description: "3x Veg Momos, 1x Cold Coffee",
      delivery_address: "8 Lake View, Bengaluru",
    },
  ];

  let added = 0;
  for (const sample of samples) {
    const response = await fetch("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(sample),
    });
    if (response.ok) {
      added += 1;
    }
  }

  await fetchQueueState();
  if (added > 0) {
    showBanner(`Loaded ${added} sample order(s) into the FIFO queue.`, "success");
  } else {
    showBanner("Sample order IDs (101–103) are already in the queue.", "info");
  }
});

fetchQueueState();
