// frontend/script.js
/*
  Coffee Rating App – client side logic
  • loadCoffees() – fetches coffee list and renders cards
  • renderCoffees(data) – creates card DOM elements
  • voteCoffee(id, button) – sends vote request, updates UI
  • showToast(message, type) – displays temporary toast (type: 'success' | 'error')
  • toggleLoading(show) – shows/hides loading overlay during initial fetch
*/

const API_BASE = 'http://localhost:5000/api'; // Adjust if Flask runs on different host/port

document.addEventListener('DOMContentLoaded', () => {
  toggleLoading(true);
  loadCoffees().finally(() => toggleLoading(false));
});

/** Show or hide the full‑screen loading overlay */
function toggleLoading(show) {
  const overlay = document.getElementById('loading-overlay');
  if (!overlay) return;
  overlay.classList.toggle('hidden', !show);
}

/** Fetch the list of coffees from the backend */
async function loadCoffees() {
  try {
    const response = await fetch(`${API_BASE}/coffees`);
    if (!response.ok) throw new Error('Network response was not ok');
    const data = await response.json();
    renderCoffees(data);
  } catch (err) {
    console.error('Error loading coffees:', err);
    showToast('Failed to load coffees. Please try again later.', 'error');
    // Show empty state
    const grid = document.getElementById('coffee-grid');
    if (grid) grid.innerHTML = '<div class="empty-state">Unable to load coffee list.</div>';
  }
}

/** Render coffee cards into the grid container */
function renderCoffees(coffees) {
  const grid = document.getElementById('coffee-grid');
  if (!grid) return;
  if (!coffees || coffees.length === 0) {
    grid.innerHTML = '<div class="empty-state">No coffee data available.</div>';
    return;
  }
  const fragment = document.createDocumentFragment();
  coffees.forEach(coffee => {
    const card = document.createElement('div');
    card.className = 'coffee-card';
    card.innerHTML = `
      <img src="${coffee.image_url}" alt="${coffee.name}" class="coffee-image" />
      <div class="coffee-content">
        <h2 class="coffee-title">${coffee.name}</h2>
        <p class="coffee-description">${coffee.description}</p>
        <div class="coffee-votes" id="votes-${coffee.id}">Votes: ${coffee.votes}</div>
        <button class="vote-btn" id="vote-btn-${coffee.id}" onclick="voteCoffee(${coffee.id}, this)">👍 Vote</button>
      </div>
    `;
    fragment.appendChild(card);
  });
  grid.appendChild(fragment);
}

/** Handle vote button click */
async function voteCoffee(coffeeId, button) {
  // Disable to prevent double clicks
  button.disabled = true;
  const originalText = button.textContent;
  button.innerHTML = `<span class="spinner"></span> Voting...`;
  try {
    const response = await fetch(`${API_BASE}/coffees/${coffeeId}/vote`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'Vote failed');
    // Update vote count displayed
    const votesEl = document.getElementById(`votes-${coffeeId}`);
    if (votesEl) votesEl.textContent = `Votes: ${result.votes}`;
    showToast('✅ Vote added successfully!', 'success');
  } catch (err) {
    console.error('Vote error:', err);
    showToast('❌ Failed to vote. Please try again.', 'error');
  } finally {
    button.disabled = false;
    button.textContent = originalText;
  }
}

/** Show a toast notification */
function showToast(message, type = 'success') {
  const toast = document.getElementById('toast');
  if (!toast) return;
  toast.textContent = message;
  toast.className = `toast show ${type}`;
  // Auto‑dismiss after 3 seconds
  setTimeout(() => {
    toast.className = 'toast';
  }, 3000);
}
