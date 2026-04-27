// ─── CONFIG ───────────────────────────────────────────────────────────────────
const API_BASE = window.INKWELL_API || "http://127.0.0.1:8000";

// ─── TOKEN HELPERS ────────────────────────────────────────────────────────────
const Auth = {
  getToken: () => localStorage.getItem("inkwell_token"),
  getUser: () => {
    try { return JSON.parse(localStorage.getItem("inkwell_user")); }
    catch { return null; }
  },
  isLoggedIn: () => !!localStorage.getItem("inkwell_token"),
  save: (token, user) => {
    localStorage.setItem("inkwell_token", token);
    localStorage.setItem("inkwell_user", JSON.stringify(user));
  },
  clear: () => {
    localStorage.removeItem("inkwell_token");
    localStorage.removeItem("inkwell_user");
  },
  logout: () => {
    Auth.clear();
    window.location.href = "/pages/home.html";
  },
};

// ─── FETCH WRAPPER ────────────────────────────────────────────────────────────
async function apiFetch(path, options = {}) {
  const token = Auth.getToken();
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401) { Auth.clear(); }

  if (!res.ok) {
    let errMsg = `HTTP ${res.status}`;
    try {
      const data = await res.json();
      errMsg = data.detail || JSON.stringify(data);
    } catch {}
    throw new Error(errMsg);
  }

  if (res.status === 204) return null;
  return res.json();
}

// ─── API METHODS ──────────────────────────────────────────────────────────────
const API = {
  // Auth
  signup: (data) => apiFetch("/auth/signup", { method: "POST", body: JSON.stringify(data) }),
  login: (data) => apiFetch("/auth/login", { method: "POST", body: JSON.stringify(data) }),
  me: () => apiFetch("/auth/me"),
  updateMe: (data) => apiFetch("/auth/me", { method: "PUT", body: JSON.stringify(data) }),
  getUser: (username) => apiFetch(`/auth/users/${username}`),

  // Blogs
  getBlogs: (params = {}) => {
    const q = new URLSearchParams(params).toString();
    return apiFetch(`/blogs${q ? "?" + q : ""}`);
  },
  getBlog: (id) => apiFetch(`/blogs/${id}`),
  createBlog: (data) => apiFetch("/blogs", { method: "POST", body: JSON.stringify(data) }),
  updateBlog: (id, data) => apiFetch(`/blogs/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteBlog: (id) => apiFetch(`/blogs/${id}`, { method: "DELETE" }),
  getTrending: (limit = 6) => apiFetch(`/blogs/trending?limit=${limit}`),
  getRecent: (limit = 6) => apiFetch(`/blogs/recent?limit=${limit}`),
  getCategories: () => apiFetch("/blogs/categories"),

  // Likes
  toggleLike: (blogId) => apiFetch(`/likes?blog_id=${blogId}`, { method: "POST" }),
  getMyLikes: () => apiFetch("/likes"),
  checkLiked: (blogId) => apiFetch(`/blogs/${blogId}/liked`),

  // Comments
  getComments: (blogId) => apiFetch(`/blogs/${blogId}/comments`),
  addComment: (blogId, data) => apiFetch(`/blogs/${blogId}/comments`, { method: "POST", body: JSON.stringify(data) }),
  deleteComment: (commentId) => apiFetch(`/comments/${commentId}`, { method: "DELETE" }),

  // Bookmarks
  toggleBookmark: (blogId) => apiFetch(`/bookmarks?blog_id=${blogId}`, { method: "POST" }),
  getBookmarks: () => apiFetch("/bookmarks"),
  checkBookmarked: (blogId) => apiFetch(`/blogs/${blogId}/bookmarked`),

  // Recently Viewed
  getRecentlyViewed: (limit = 6) => apiFetch(`/recently-viewed?limit=${limit}`),

  // Analytics
  getAnalytics: () => apiFetch("/analytics/me"),
};

// ─── TOAST NOTIFICATIONS ──────────────────────────────────────────────────────
function showToast(message, type = "success") {
  const existing = document.querySelector(".inkwell-toast");
  if (existing) existing.remove();

  const toast = document.createElement("div");
  toast.className = `inkwell-toast inkwell-toast--${type}`;
  toast.innerHTML = `
    <span class="toast-icon">${type === "success" ? "✓" : type === "error" ? "✕" : "ℹ"}</span>
    <span>${message}</span>
  `;
  document.body.appendChild(toast);
  requestAnimationFrame(() => toast.classList.add("show"));
  setTimeout(() => { toast.classList.remove("show"); setTimeout(() => toast.remove(), 400); }, 3500);
}

// ─── FORMAT HELPERS ───────────────────────────────────────────────────────────
function formatDate(dateStr) {
  if (!dateStr) return "";
  const d = new Date(dateStr);
  return d.toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric" });
}

function timeAgo(dateStr) {
  if (!dateStr) return "";
  const now = Date.now();
  const then = new Date(dateStr).getTime();
  const diff = now - then;
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  if (days < 30) return `${days}d ago`;
  return formatDate(dateStr);
}

function getAvatar(user) {
  if (user?.avatar_url) return user.avatar_url;
  const name = user?.full_name || user?.username || "U";
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(name)}&background=6366f1&color=fff&size=80`;
}

// ─── BLOG CARD RENDERER ───────────────────────────────────────────────────────
function renderBlogCard(blog, opts = {}) {
  const isLiked = opts.liked || false;
  const isBookmarked = opts.bookmarked || false;
  const tags = blog.tags ? blog.tags.split(",").slice(0, 2).map(t =>
    `<span class="tag">${t.trim()}</span>`).join("") : "";

  return `
    <article class="blog-card" data-id="${blog.id}">
      <a href="/pages/blog.html?id=${blog.id}" class="card-image-link">
        <div class="card-image">
          <img src="${blog.cover_image || 'https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=600'}"
               alt="${escHtml(blog.title)}" loading="lazy"
               onerror="this.src='https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=600'">
          <div class="card-category">${escHtml(blog.category)}</div>
        </div>
      </a>
      <div class="card-body">
        <div class="card-meta">
          <img class="author-avatar" src="${getAvatar(blog.author)}" alt="${escHtml(blog.author?.username || '')}">
          <span class="author-name">${escHtml(blog.author?.full_name || blog.author?.username || "Anonymous")}</span>
          <span class="meta-dot">·</span>
          <span class="meta-time">${timeAgo(blog.created_at)}</span>
          <span class="meta-dot">·</span>
          <span class="meta-read">${blog.read_time} min read</span>
        </div>
        <a href="/pages/blog.html?id=${blog.id}" class="card-title-link">
          <h3 class="card-title">${escHtml(blog.title)}</h3>
        </a>
        <p class="card-excerpt">${escHtml(blog.excerpt || "")}</p>
        ${tags ? `<div class="card-tags">${tags}</div>` : ""}
        <div class="card-footer">
          <div class="card-stats">
            <button class="stat-btn like-btn ${isLiked ? 'liked' : ''}" data-blog-id="${blog.id}" onclick="handleLike(event, ${blog.id})">
              <svg viewBox="0 0 24 24" fill="${isLiked ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
              </svg>
              <span class="like-count">${blog.likes_count}</span>
            </button>
            <span class="stat-btn">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                <circle cx="12" cy="12" r="3"></circle>
              </svg>
              ${blog.views}
            </span>
            <span class="stat-btn">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
              </svg>
              ${blog.comments_count}
            </span>
          </div>
          <div class="card-actions">
            <button class="icon-btn bookmark-btn ${isBookmarked ? 'bookmarked' : ''}" data-blog-id="${blog.id}" onclick="handleBookmark(event, ${blog.id})" title="Bookmark">
              <svg viewBox="0 0 24 24" fill="${isBookmarked ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2">
                <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"></path>
              </svg>
            </button>
            <a href="/pages/blog.html?id=${blog.id}" class="read-more-btn">Read →</a>
          </div>
        </div>
      </div>
    </article>`;
}

function escHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// ─── LIKE / BOOKMARK HANDLERS ─────────────────────────────────────────────────
async function handleLike(event, blogId) {
  event.preventDefault();
  event.stopPropagation();
  if (!Auth.isLoggedIn()) { showToast("Please login to like blogs", "info"); return; }
  try {
    const btn = event.currentTarget;
    const res = await API.toggleLike(blogId);
    btn.classList.toggle("liked", res.liked);
    btn.querySelector("svg").setAttribute("fill", res.liked ? "currentColor" : "none");
    btn.querySelector(".like-count").textContent = res.likes_count;
    showToast(res.liked ? "Added to liked!" : "Removed from liked");
  } catch (e) { showToast(e.message, "error"); }
}

async function handleBookmark(event, blogId) {
  event.preventDefault();
  event.stopPropagation();
  if (!Auth.isLoggedIn()) { showToast("Please login to bookmark blogs", "info"); return; }
  try {
    const btn = event.currentTarget;
    const res = await API.toggleBookmark(blogId);
    btn.classList.toggle("bookmarked", res.bookmarked);
    btn.querySelector("svg").setAttribute("fill", res.bookmarked ? "currentColor" : "none");
    showToast(res.bookmarked ? "Bookmarked!" : "Bookmark removed");
  } catch (e) { showToast(e.message, "error"); }
}

// ─── NAVBAR STATE ─────────────────────────────────────────────────────────────
function updateNavAuth() {
  const user = Auth.getUser();
  const loginBtns = document.querySelectorAll(".nav-login");
  const signupBtns = document.querySelectorAll(".nav-signup");
  const authArea = document.querySelector(".nav-auth");
  const userMenu = document.querySelector(".nav-user");

  if (user && Auth.isLoggedIn()) {
    loginBtns.forEach(b => b.style.display = "none");
    signupBtns.forEach(b => b.style.display = "none");
    if (userMenu) {
      userMenu.style.display = "flex";
      const avatar = userMenu.querySelector(".user-avatar");
      const uname = userMenu.querySelector(".user-name");
      if (avatar) avatar.src = getAvatar(user);
      if (uname) uname.textContent = user.username;
    }
  } else {
    loginBtns.forEach(b => b.style.display = "");
    signupBtns.forEach(b => b.style.display = "");
    if (userMenu) userMenu.style.display = "none";
  }
}