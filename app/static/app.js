const state = { books: [], members: [], categories: [], loans: [], loanFilter: "all" };
const titles = { dashboard: "Dashboard", books: "Books", members: "Members", categories: "Categories", loans: "Loans" };

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const escapeHtml = (value) => String(value ?? "").replace(/[&<>'"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;","'":"&#39;",'"':"&quot;"}[c]));

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) }
  });
  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      detail = Array.isArray(body.detail) ? body.detail.map(item => item.msg).join(", ") : body.detail || detail;
    } catch (_) {}
    throw new Error(detail);
  }
  return response.status === 204 ? null : response.json();
}

function notify(text, type = "success") {
  const message = $("#message");
  message.textContent = text;
  message.className = `message show ${type}`;
  clearTimeout(notify.timer);
  notify.timer = setTimeout(() => message.className = "message", 3400);
}

function showView(view) {
  $$(".view").forEach(node => node.classList.toggle("active", node.id === `${view}-view`));
  $$(".nav-link").forEach(node => node.classList.toggle("active", node.dataset.view === view));
  $("#page-title").textContent = titles[view];
  document.title = `${titles[view]} | ShelfWise`;
  $(".sidebar").classList.remove("open");
  history.replaceState(null, "", `#${view}`);
  loadView(view);
}

async function loadView(view) {
  try {
    if (view === "dashboard") await loadDashboard();
    if (view === "books") await loadBooks();
    if (view === "members") await loadMembers();
    if (view === "categories") await loadCategories();
    if (view === "loans") await loadLoans();
  } catch (error) { notify(error.message, "error"); }
}

async function loadDashboard() {
  const [stats, loans] = await Promise.all([api("/api/dashboard"), api("/api/loans?limit=6")]);
  const cards = [
    ["▤", "Book titles", stats.total_books], ["▦", "Total copies", stats.total_copies],
    ["✓", "Available", stats.available_copies], ["♙", "Members", stats.members],
    ["↗", "Active loans", stats.active_loans], ["!", "Overdue", stats.overdue_loans]
  ];
  $("#stats").innerHTML = cards.map(([icon, label, value]) => `<article class="stat-card"><span class="stat-icon">${icon}</span><strong>${value}</strong><small>${label}</small></article>`).join("");
  $("#recent-loans").innerHTML = loans.length ? loans.map(loan => `<tr><td class="primary-cell"><strong>${escapeHtml(loan.book_title)}</strong></td><td>${escapeHtml(loan.member_name)}</td><td>${formatDate(loan.due_at)}</td><td><span class="badge ${loan.status}">${loan.status}</span></td></tr>`).join("") : emptyRow(4, "No loan activity yet");
}

async function loadCategories() {
  state.categories = await api("/api/categories");
  $("#category-count").textContent = `${state.categories.length} categor${state.categories.length === 1 ? "y" : "ies"}`;
  $("#categories-table").innerHTML = state.categories.length ? state.categories.map(category => `<tr><td class="primary-cell"><strong>${escapeHtml(category.name)}</strong></td><td>#${category.id}</td><td class="actions"><button onclick="editCategory(${category.id})">Edit</button><button class="danger" onclick="deleteCategory(${category.id})">Delete</button></td></tr>`).join("") : emptyRow(3, "No categories yet");
  refreshCategoryOptions();
}

function refreshCategoryOptions() {
  $("#book-category").innerHTML = `<option value="">Choose category</option>` + state.categories.map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`).join("");
}

async function loadBooks(query = "") {
  if (!state.categories.length) await loadCategories();
  state.books = await api(`/api/books${query ? `?q=${encodeURIComponent(query)}` : ""}`);
  $("#book-count").textContent = `${state.books.length} book title${state.books.length === 1 ? "" : "s"}`;
  $("#books-table").innerHTML = state.books.length ? state.books.map(book => `<tr><td class="primary-cell"><strong>${escapeHtml(book.title)}</strong><small>${escapeHtml(book.author)} · ${escapeHtml(book.isbn)}</small></td><td>${escapeHtml(book.category_name)}</td><td>${book.total_copies}</td><td>${book.available_copies}</td><td class="actions"><button onclick="editBook(${book.id})">Edit</button><button class="danger" onclick="deleteBook(${book.id})">Delete</button></td></tr>`).join("") : emptyRow(5, "No matching books");
}

async function loadMembers() {
  state.members = await api("/api/members");
  $("#member-count").textContent = `${state.members.length} member${state.members.length === 1 ? "" : "s"}`;
  $("#members-table").innerHTML = state.members.length ? state.members.map(member => `<tr><td class="primary-cell"><strong>${escapeHtml(member.name)}</strong></td><td>${escapeHtml(member.email)}</td><td class="actions"><button onclick="editMember(${member.id})">Edit</button><button class="danger" onclick="deleteMember(${member.id})">Delete</button></td></tr>`).join("") : emptyRow(3, "No members yet");
}

async function loadLoans() {
  const [loans, books, members] = await Promise.all([api("/api/loans"), api("/api/books"), api("/api/members")]);
  state.loans = loans; state.books = books; state.members = members;
  renderLoans();
  $("#loan-member").innerHTML = `<option value="">Choose member</option>` + members.map(m => `<option value="${m.id}">${escapeHtml(m.name)}</option>`).join("");
  const available = books.filter(book => book.available_copies > 0);
  $("#loan-book").innerHTML = `<option value="">Choose available book</option>` + available.map(b => `<option value="${b.id}">${escapeHtml(b.title)} (${b.available_copies} available)</option>`).join("");
}

function renderLoans() {
  const rows = state.loans.filter(loan => state.loanFilter === "all" || loan.status === state.loanFilter || (state.loanFilter === "active" && loan.status === "overdue"));
  $("#loan-count").textContent = `${rows.length} loan${rows.length === 1 ? "" : "s"}`;
  $("#loans-table").innerHTML = rows.length ? rows.map(loan => `<tr><td class="primary-cell"><strong>${escapeHtml(loan.book_title)}</strong></td><td>${escapeHtml(loan.member_name)}</td><td>${formatDate(loan.borrowed_at)}</td><td>${formatDate(loan.due_at)}</td><td><span class="badge ${loan.status}">${loan.status}</span></td><td class="actions">${loan.returned_at ? "" : `<button onclick="returnLoan(${loan.id})">Return</button>`}</td></tr>`).join("") : emptyRow(6, "No loans in this view");
}

const formatDate = value => new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric", year: "numeric" }).format(new Date(value));
const emptyRow = (columns, text) => `<tr><td class="empty" colspan="${columns}">${text}</td></tr>`;

function resetBookForm() { $("#book-form").reset(); $("#book-id").value = ""; $("#book-copies").value = 1; $("#book-form-title").textContent = "Add a book"; $("#book-cancel").classList.add("hidden"); }
function resetMemberForm() { $("#member-form").reset(); $("#member-id").value = ""; $("#member-form-title").textContent = "Add a member"; $("#member-cancel").classList.add("hidden"); }
function resetCategoryForm() { $("#category-form").reset(); $("#category-id").value = ""; $("#category-form-title").textContent = "Add a category"; $("#category-cancel").classList.add("hidden"); }

window.editBook = id => { const b = state.books.find(x => x.id === id); if (!b) return; $("#book-id").value = b.id; $("#book-title").value = b.title; $("#book-author").value = b.author; $("#book-isbn").value = b.isbn; $("#book-category").value = b.category_id; $("#book-copies").value = b.total_copies; $("#book-form-title").textContent = "Edit book"; $("#book-cancel").classList.remove("hidden"); window.scrollTo({ top: 0, behavior: "smooth" }); };
window.editMember = id => { const m = state.members.find(x => x.id === id); if (!m) return; $("#member-id").value = m.id; $("#member-name").value = m.name; $("#member-email").value = m.email; $("#member-form-title").textContent = "Edit member"; $("#member-cancel").classList.remove("hidden"); };
window.editCategory = id => { const c = state.categories.find(x => x.id === id); if (!c) return; $("#category-id").value = c.id; $("#category-name").value = c.name; $("#category-form-title").textContent = "Edit category"; $("#category-cancel").classList.remove("hidden"); };

async function remove(path, success, reload) { if (!confirm("Delete this record? This action cannot be undone.")) return; try { await api(path, { method: "DELETE" }); notify(success); await reload(); } catch (error) { notify(error.message, "error"); } }
window.deleteBook = id => remove(`/api/books/${id}`, "Book deleted", loadBooks);
window.deleteMember = id => remove(`/api/members/${id}`, "Member deleted", loadMembers);
window.deleteCategory = id => remove(`/api/categories/${id}`, "Category deleted", loadCategories);
window.returnLoan = async id => { try { await api(`/api/loans/${id}/return`, { method: "POST" }); notify("Book returned successfully"); await loadLoans(); } catch (error) { notify(error.message, "error"); } };

document.addEventListener("click", event => {
  const viewButton = event.target.closest("[data-view]");
  if (viewButton) { event.preventDefault(); showView(viewButton.dataset.view); }
  const filter = event.target.closest("[data-loan-filter]");
  if (filter) { state.loanFilter = filter.dataset.loanFilter; $$(".filter").forEach(b => b.classList.toggle("active", b === filter)); renderLoans(); }
});

$("#menu-button").addEventListener("click", () => $(".sidebar").classList.toggle("open"));
$("#book-cancel").addEventListener("click", resetBookForm);
$("#member-cancel").addEventListener("click", resetMemberForm);
$("#category-cancel").addEventListener("click", resetCategoryForm);

let searchTimer;
$("#book-search").addEventListener("input", event => { clearTimeout(searchTimer); searchTimer = setTimeout(() => loadBooks(event.target.value.trim()), 250); });

$("#book-form").addEventListener("submit", async event => {
  event.preventDefault();
  const id = $("#book-id").value;
  const body = { title: $("#book-title").value, author: $("#book-author").value, isbn: $("#book-isbn").value, category_id: Number($("#book-category").value), total_copies: Number($("#book-copies").value) };
  try { await api(id ? `/api/books/${id}` : "/api/books", { method: id ? "PUT" : "POST", body: JSON.stringify(body) }); notify(id ? "Book updated" : "Book added"); resetBookForm(); await loadBooks(); } catch (error) { notify(error.message, "error"); }
});

$("#member-form").addEventListener("submit", async event => {
  event.preventDefault(); const id = $("#member-id").value; const body = { name: $("#member-name").value, email: $("#member-email").value };
  try { await api(id ? `/api/members/${id}` : "/api/members", { method: id ? "PUT" : "POST", body: JSON.stringify(body) }); notify(id ? "Member updated" : "Member added"); resetMemberForm(); await loadMembers(); } catch (error) { notify(error.message, "error"); }
});

$("#category-form").addEventListener("submit", async event => {
  event.preventDefault(); const id = $("#category-id").value; const body = { name: $("#category-name").value };
  try { await api(id ? `/api/categories/${id}` : "/api/categories", { method: id ? "PUT" : "POST", body: JSON.stringify(body) }); notify(id ? "Category updated" : "Category added"); resetCategoryForm(); await loadCategories(); } catch (error) { notify(error.message, "error"); }
});

$("#loan-form").addEventListener("submit", async event => {
  event.preventDefault();
  const due = $("#loan-due").value;
  const body = { book_id: Number($("#loan-book").value), member_id: Number($("#loan-member").value), due_at: due ? new Date(due).toISOString() : null };
  try { await api("/api/loans", { method: "POST", body: JSON.stringify(body) }); notify("Book checked out successfully"); event.target.reset(); await loadLoans(); } catch (error) { notify(error.message, "error"); }
});

showView(titles[location.hash.slice(1)] ? location.hash.slice(1) : "dashboard");
