const API_BASE = "http://127.0.0.1:8000";

// Add subscription
document.getElementById("subscriptionForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const sub = {
        name: document.getElementById("name").value,
        amount: parseFloat(document.getElementById("amount").value),
        billing_cycle: document.getElementById("billing_cycle").value,
        start_date: document.getElementById("start_date").value,
        next_due_date: document.getElementById("next_due_date").value
    };

    const res = await fetch(`${API_BASE}/subscriptions`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(sub)
    });

    if (res.ok) {
        document.getElementById("subscriptionForm").reset();
        loadSubscriptions();
        loadUpcoming();
    } else {
        alert("Failed to add subscription");
    }
});

// Load all subscriptions
async function loadSubscriptions() {
    const res = await fetch(`${API_BASE}/subscriptions`);
    const subs = await res.json();
    const list = document.getElementById("subscriptionsList");
    list.innerHTML = "";
    subs.forEach(sub => {
        const li = document.createElement("li");
        li.innerHTML = `${sub.name} - $${sub.amount} (${sub.billing_cycle}) - Next Due: ${sub.next_due_date} 
    <button class="delete-btn" onclick="showDeleteModal('${sub.id}')">Delete</button>`;

        list.appendChild(li);
    });
}

// Load upcoming subscriptions
async function loadUpcoming() {
    const res = await fetch(`${API_BASE}/subscriptions/upcoming`);
    const subs = await res.json();
    const list = document.getElementById("upcomingList");
    list.innerHTML = "";
    subs.forEach(sub => {
        const li = document.createElement("li");
        li.textContent = `${sub.name} - Next Due: ${sub.next_due_date}`;
        list.appendChild(li);
    });
}

let subscriptionToDelete = null;

function showDeleteModal(id) {
    subscriptionToDelete = id;
    document.getElementById("deleteModal").style.display = "flex";
}

document.getElementById("confirmBtn").addEventListener("click", async () => {
    if (!subscriptionToDelete) return;
    const res = await fetch(`${API_BASE}/subscriptions/${subscriptionToDelete}`, { method: "DELETE" });
    if (res.ok) {
        loadSubscriptions();
        loadUpcoming();
    } else {
        alert("Failed to delete subscription");
    }
    subscriptionToDelete = null;
    document.getElementById("deleteModal").style.display = "none";
});

document.getElementById("cancelBtn").addEventListener("click", () => {
    subscriptionToDelete = null;
    document.getElementById("deleteModal").style.display = "none";
});


loadSubscriptions();
loadUpcoming();
