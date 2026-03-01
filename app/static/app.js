/* =============================================================
   ScoutLens — Vanilla SPA
   ============================================================= */

// ── API helper ──────────────────────────────────────────────
const API = {
  async get(path) {
    const res = await fetch(`/api/v1${path}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
  },
};

// ── Client-side cache ────────────────────────────────────────
const state = {
  teams: null,
  players: null,
};

// ── Formatters ───────────────────────────────────────────────
const fmt = {
  date(str) {
    if (!str) return "—";
    return new Date(str).toLocaleDateString("en-GB", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  },
  num(val, decimals = 2) {
    if (val == null) return "—";
    return Number(val).toFixed(decimals);
  },
};

// ── Helpers ──────────────────────────────────────────────────
function positionBadge(pos) {
  if (!pos) return "";
  const p = pos.toUpperCase();
  const cls =
    p.startsWith("F") ? "badge-fw" :
    p.startsWith("M") ? "badge-mf" :
    p.startsWith("D") ? "badge-df" :
    p.startsWith("G") ? "badge-gk" : "badge-default";
  return `<span class="badge ${cls}">${pos}</span>`;
}

function metricBar(label, value, max) {
  const pct = max > 0 ? Math.min(100, (value / max) * 100) : 0;
  return `
    <div class="metric-row">
      <div class="metric-row-header">
        <span>${label}</span>
        <span class="metric-row-value">${value}</span>
      </div>
      <div class="metric-bar-track">
        <div class="metric-bar-fill" style="width:${pct}%"></div>
      </div>
    </div>`;
}

function teamName(id) {
  if (!state.teams) return `Team #${id}`;
  const t = state.teams.find((t) => t.id === id);
  return t ? t.name : `Team #${id}`;
}

// ── Health check ─────────────────────────────────────────────
async function checkHealth() {
  const dot = document.getElementById("status-dot");
  const label = document.getElementById("status-label");
  try {
    const res = await fetch("/health");
    if (res.ok) {
      dot.className = "status-dot status-healthy";
      label.textContent = "API healthy";
    } else {
      throw new Error();
    }
  } catch {
    dot.className = "status-dot status-unhealthy";
    label.textContent = "API unreachable";
  }
}

// ── Dashboard ────────────────────────────────────────────────
async function renderDashboard() {
  const content = document.getElementById("content");
  content.innerHTML = `<div class="loading-wrap">
    ${Array(4).fill('<div class="skeleton-card"></div>').join("")}
  </div>`;

  try {
    const [teams, players, matches] = await Promise.all([
      API.get("/teams/"),
      API.get("/players/"),
      API.get("/matches/"),
    ]);

    state.teams = teams;
    state.players = players;

    // Stats summary
    const statsHtml = `
      <div class="stat-grid">
        <div class="stat-card">
          <div class="stat-card-label">Teams</div>
          <div class="stat-card-value">${teams.length}</div>
        </div>
        <div class="stat-card">
          <div class="stat-card-label">Players</div>
          <div class="stat-card-value">${players.length}</div>
        </div>
        <div class="stat-card">
          <div class="stat-card-label">Matches</div>
          <div class="stat-card-value">${matches.length}</div>
        </div>
        <div class="stat-card">
          <div class="stat-card-label">Competitions</div>
          <div class="stat-card-value">${
            new Set(matches.map((m) => m.competition).filter(Boolean)).size
          }</div>
        </div>
      </div>`;

    // Recent matches (up to 6)
    const recent = [...matches]
      .sort((a, b) => new Date(b.match_date) - new Date(a.match_date))
      .slice(0, 6);

    const matchCards = recent
      .map(
        (m) => `
      <div class="match-card">
        <div class="match-card-header">
          <span class="match-competition">${m.competition || "Unknown"}</span>
          <span class="match-date">${fmt.date(m.match_date)}</span>
        </div>
        <div class="match-score-grid">
          <div class="match-team-name">${teamName(m.home_team_id)}</div>
          <div class="match-score">${m.home_score ?? "?"} – ${m.away_score ?? "?"}</div>
          <div class="match-team-name">${teamName(m.away_team_id)}</div>
        </div>
      </div>`
      )
      .join("");

    content.innerHTML = `
      ${statsHtml}
      <div class="section-heading">Recent Matches</div>
      <div class="match-grid">${matchCards || '<p class="empty-state">No matches yet.</p>'}</div>`;
  } catch (e) {
    content.innerHTML = `<p class="empty-state"><span class="empty-state-icon">⚠️</span><br>Failed to load dashboard.</p>`;
  }
}

// ── Players ──────────────────────────────────────────────────
async function renderPlayers() {
  const content = document.getElementById("content");
  content.innerHTML = `<div class="loading-wrap">${Array(6)
    .fill('<div class="skeleton-card"></div>')
    .join("")}</div>`;

  try {
    const [players, teams] = await Promise.all([
      state.players ? Promise.resolve(state.players) : API.get("/players/"),
      state.teams ? Promise.resolve(state.teams) : API.get("/teams/"),
    ]);
    state.players = players;
    state.teams = teams;

    let filtered = players;

    const render = () => {
      const grid = filtered
        .map(
          (p) => `
          <div class="player-card" data-id="${p.id}">
            <div class="player-card-name">${p.name}</div>
            ${positionBadge(p.position)}
            <div class="player-card-meta">
              <span>${teamName(p.current_team_id) || "No team"}</span>
              <span>${p.nationality || "—"}</span>
            </div>
          </div>`
        )
        .join("");
      document.getElementById("player-grid").innerHTML =
        grid || `<div class="empty-state"><div class="empty-state-icon">👤</div>No players found.</div>`;
    };

    content.innerHTML = `
      <div class="search-bar">
        <input id="player-search" class="search-input" type="search" placeholder="Search players…" />
      </div>
      <div id="player-grid" class="player-grid"></div>`;

    render();

    document.getElementById("player-search").addEventListener("input", (e) => {
      const q = e.target.value.toLowerCase();
      filtered = players.filter(
        (p) =>
          p.name.toLowerCase().includes(q) ||
          (p.position || "").toLowerCase().includes(q) ||
          (p.nationality || "").toLowerCase().includes(q)
      );
      render();
    });

    document.getElementById("player-grid").addEventListener("click", (e) => {
      const card = e.target.closest(".player-card");
      if (card) openPlayerModal(Number(card.dataset.id));
    });
  } catch {
    content.innerHTML = `<p class="empty-state"><span class="empty-state-icon">⚠️</span><br>Failed to load players.</p>`;
  }
}

// ── Teams ─────────────────────────────────────────────────────
async function renderTeams() {
  const content = document.getElementById("content");
  content.innerHTML = `<div class="loading-wrap">${Array(4)
    .fill('<div class="skeleton-card"></div>')
    .join("")}</div>`;

  try {
    const teams = state.teams || (await API.get("/teams/"));
    state.teams = teams;

    const emblems = ["🏟️", "⚽", "🛡️", "🎽", "🏆", "⭐"];

    const grid = teams
      .map(
        (t, i) => `
        <div class="team-card">
          <div class="team-emblem">${emblems[i % emblems.length]}</div>
          <div class="team-name">${t.name}</div>
          <div class="team-meta">${t.country || "—"}${
          t.founded_year ? ` · Est. ${t.founded_year}` : ""
        }</div>
        </div>`
      )
      .join("");

    content.innerHTML = `<div class="team-grid">${
      grid ||
      `<div class="empty-state"><div class="empty-state-icon">🛡️</div>No teams found.</div>`
    }</div>`;
  } catch {
    content.innerHTML = `<p class="empty-state"><span class="empty-state-icon">⚠️</span><br>Failed to load teams.</p>`;
  }
}

// ── Matches ──────────────────────────────────────────────────
async function renderMatches() {
  const content = document.getElementById("content");
  content.innerHTML = `<div class="loading-wrap">${Array(6)
    .fill('<div class="skeleton-card"></div>')
    .join("")}</div>`;

  try {
    const [matches, teams] = await Promise.all([
      API.get("/matches/"),
      state.teams ? Promise.resolve(state.teams) : API.get("/teams/"),
    ]);
    state.teams = teams;

    let filtered = matches;

    const render = () => {
      const cards = filtered
        .map(
          (m) => `
          <div class="match-card">
            <div class="match-card-header">
              <span class="match-competition">${m.competition || "Unknown"}</span>
              <span class="match-date">${fmt.date(m.match_date)}</span>
            </div>
            <div class="match-score-grid">
              <div class="match-team-name">${teamName(m.home_team_id)}</div>
              <div class="match-score">${m.home_score ?? "?"} – ${m.away_score ?? "?"}</div>
              <div class="match-team-name">${teamName(m.away_team_id)}</div>
            </div>
          </div>`
        )
        .join("");
      document.getElementById("match-grid").innerHTML =
        cards ||
        `<div class="empty-state"><div class="empty-state-icon">📋</div>No matches found.</div>`;
    };

    content.innerHTML = `
      <div class="search-bar">
        <input id="match-search" class="search-input" type="search" placeholder="Search by competition or team…" />
      </div>
      <div id="match-grid" class="match-grid"></div>`;

    render();

    document.getElementById("match-search").addEventListener("input", (e) => {
      const q = e.target.value.toLowerCase();
      filtered = matches.filter((m) => {
        const comp = (m.competition || "").toLowerCase();
        const home = teamName(m.home_team_id).toLowerCase();
        const away = teamName(m.away_team_id).toLowerCase();
        return comp.includes(q) || home.includes(q) || away.includes(q);
      });
      render();
    });
  } catch {
    content.innerHTML = `<p class="empty-state"><span class="empty-state-icon">⚠️</span><br>Failed to load matches.</p>`;
  }
}

// ── Player metrics modal ─────────────────────────────────────
async function openPlayerModal(id) {
  const overlay = document.getElementById("modal-overlay");
  const modalContent = document.getElementById("modal-content");

  overlay.hidden = false;
  modalContent.innerHTML = `<div class="loading-wrap"><div class="skeleton-card"></div></div>`;

  try {
    const [player, metrics] = await Promise.all([
      API.get(`/players/${id}`),
      API.get(`/players/${id}/metrics`),
    ]);

    const gp90  = fmt.num(metrics.goals_per_90,   2);
    const ap90  = fmt.num(metrics.assists_per_90, 2);
    const avgR  = fmt.num(metrics.avg_rating,     2);
    const perfI = fmt.num(metrics.performance_index, 2);

    modalContent.innerHTML = `
      <h2>${player.name}</h2>
      <p class="modal-sub">
        ${positionBadge(player.position)}
        ${player.nationality ? `<span style="margin-left:6px;color:var(--text-secondary)">${player.nationality}</span>` : ""}
      </p>

      <div class="perf-index-wrap">
        <div class="perf-index-label">Performance Index</div>
        <div class="perf-index-value">${perfI}</div>
      </div>

      ${metricBar("Goals per 90", gp90, 1)}
      ${metricBar("Assists per 90", ap90, 1)}
      ${metricBar("Average Rating", avgR, 10)}
    `;
  } catch {
    modalContent.innerHTML = `<p class="empty-state">Failed to load metrics.</p>`;
  }
}

// ── Navigation ───────────────────────────────────────────────
const PAGE_TITLES = {
  dashboard: "Dashboard",
  players: "Players",
  teams: "Teams",
  matches: "Matches",
};

const PAGE_RENDERERS = {
  dashboard: renderDashboard,
  players:   renderPlayers,
  teams:     renderTeams,
  matches:   renderMatches,
};

function navigate(page) {
  const validPage = PAGE_RENDERERS[page] ? page : "dashboard";

  // Update active nav
  document.querySelectorAll(".nav-item").forEach((el) => {
    el.classList.toggle("active", el.dataset.page === validPage);
  });

  // Update page title
  document.getElementById("page-title").textContent = PAGE_TITLES[validPage];

  // Render
  PAGE_RENDERERS[validPage]();
}

// ── Boot ─────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  // Modal close
  document.getElementById("modal-close").addEventListener("click", () => {
    document.getElementById("modal-overlay").hidden = true;
  });
  document.getElementById("modal-overlay").addEventListener("click", (e) => {
    if (e.target === e.currentTarget) {
      document.getElementById("modal-overlay").hidden = true;
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") document.getElementById("modal-overlay").hidden = true;
  });

  // Hash-based routing
  function routeFromHash() {
    const page = location.hash.replace("#", "") || "dashboard";
    navigate(page);
  }
  window.addEventListener("hashchange", routeFromHash);

  // Nav click — let hash change drive navigation
  document.querySelectorAll(".nav-item").forEach((el) => {
    el.addEventListener("click", () => navigate(el.dataset.page));
  });

  checkHealth();
  routeFromHash();
});
