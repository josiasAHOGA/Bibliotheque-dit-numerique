<template>
  <div>
    <!-- Welcome Banner -->
    <div class="welcome-banner anim-slide d1">
      <div class="wb-left">
        <div class="wb-greeting">Bienvenue 👋</div>
        <div class="wb-title">Bibliothèque Numérique DIT</div>
        <div class="wb-sub">Groupe 2 · Master 1 Intelligence Artificielle · 2025–2026</div>
      </div>
      <div class="wb-right">
        <div class="wb-stat">
          <div class="wb-stat-val">{{ statsReady ? total : '—' }}</div>
          <div class="wb-stat-lbl">livres au catalogue</div>
        </div>
      </div>
    </div>

    <!-- KPI Cards -->
    <div class="kpi-row">
      <div v-for="(kpi, i) in kpis" :key="kpi.label"
           class="kpi-card anim-slide"
           :class="'d' + (i+1)"
           :style="{ '--kpi-color': kpi.color, '--kpi-bg': kpi.bg }">
        <div class="kpi-top">
          <div class="kpi-icon-wrap">{{ kpi.icon }}</div>
          <div class="kpi-trend" :class="kpi.trendUp ? 'trend-up' : 'trend-ok'">
            {{ kpi.trend }}
          </div>
        </div>
        <div class="kpi-val anim-count" :class="'d' + (i+2)">{{ kpi.val }}</div>
        <div class="kpi-label">{{ kpi.label }}</div>
        <div class="kpi-detail">{{ kpi.detail }}</div>
        <div class="kpi-bar-wrap">
          <div class="kpi-bar" :style="{ width: kpi.pct + '%', background: kpi.color }"></div>
        </div>
      </div>
    </div>

    <!-- Charts Row -->
    <div class="charts-row">

      <!-- Disponibilité livres - Donut -->
      <div class="card chart-card anim-slide d2">
        <div class="card-header">
          <span class="card-title">📊 Disponibilité des livres</span>
          <span class="badge badge-navy">Temps réel</span>
        </div>
        <div class="card-body">
          <div class="donut-container">
            <svg viewBox="0 0 160 160" class="donut-svg">
              <circle cx="80" cy="80" r="60" fill="none" stroke="#f1f5f9" stroke-width="20"/>
              <!-- Empruntés -->
              <circle cx="80" cy="80" r="60" fill="none"
                stroke="#ef4444" stroke-width="20"
                :stroke-dasharray="donutEmpruntes + ' ' + donutCirc"
                stroke-dashoffset="94.25"
                stroke-linecap="round"
                style="transition:stroke-dasharray 1s ease;transform:rotate(-90deg);transform-origin:80px 80px"/>
              <!-- Disponibles -->
              <circle cx="80" cy="80" r="60" fill="none"
                stroke="#10b981" stroke-width="20"
                :stroke-dasharray="donutDispos + ' ' + donutCirc"
                :stroke-dashoffset="donutDispoOffset"
                stroke-linecap="round"
                style="transition:all 1s ease;transform:rotate(-90deg);transform-origin:80px 80px"/>
              <!-- Center -->
              <text x="80" y="74" text-anchor="middle" font-size="26" font-weight="900" fill="#0a2540">{{ stats.livres.disponibles }}</text>
              <text x="80" y="90" text-anchor="middle" font-size="9.5" fill="#64748b" font-weight="500">disponibles</text>
            </svg>
            <div class="donut-legend">
              <div class="dl-item" v-for="item in livreLegend" :key="item.label">
                <span class="dl-dot" :style="{ background: item.color }"></span>
                <span class="dl-label">{{ item.label }}</span>
                <span class="dl-val">{{ item.val }}</span>
                <span class="dl-pct">({{ item.pct }}%)</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Membres par type - Bar chart -->
      <div class="card chart-card anim-slide d3">
        <div class="card-header">
          <span class="card-title">👥 Répartition des membres</span>
          <span class="badge badge-navy">{{ stats.users.total }} membres</span>
        </div>
        <div class="card-body">
          <div class="bar-chart-wrap">
            <div v-for="(item, i) in userTypes" :key="item.label" class="bar-row">
              <div class="bar-label-wrap">
                <span class="bar-emoji">{{ item.emoji }}</span>
                <span class="bar-label">{{ item.label }}</span>
                <span class="bar-num">{{ item.val }}</span>
              </div>
              <div class="bar-track">
                <div class="bar-fill"
                  :style="{ width: item.pct + '%', background: item.grad, transitionDelay: (i * 0.1) + 's' }">
                </div>
                <span class="bar-pct">{{ item.pct }}%</span>
              </div>
            </div>
          </div>
          <div class="user-pills">
            <div v-for="item in userTypes" :key="item.label" class="user-pill" :style="{ '--pc': item.color }">
              <span>{{ item.emoji }}</span>
              <span class="up-val">{{ item.val }}</span>
              <span class="up-lab">{{ item.short }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Emprunts - Status chart -->
      <div class="card chart-card anim-slide d4">
        <div class="card-header">
          <span class="card-title">🔄 État des emprunts</span>
          <span class="badge badge-navy">{{ stats.emprunts.total }} total</span>
        </div>
        <div class="card-body">
          <div class="emp-chart">
            <div class="emp-ring-wrap">
              <svg viewBox="0 0 100 100" class="emp-ring-svg">
                <circle cx="50" cy="50" r="38" fill="none" stroke="#f1f5f9" stroke-width="12"/>
                <circle cx="50" cy="50" r="38" fill="none"
                  stroke="#10b981" stroke-width="12"
                  :stroke-dasharray="empRing(stats.emprunts.retours) + ' ' + (2*Math.PI*38)"
                  stroke-dashoffset="59.7"
                  style="transition:stroke-dasharray 1s ease;transform:rotate(-90deg);transform-origin:50px 50px"/>
                <text x="50" y="46" text-anchor="middle" font-size="16" font-weight="900" fill="#0a2540">{{ stats.emprunts.total }}</text>
                <text x="50" y="57" text-anchor="middle" font-size="7" fill="#64748b">emprunts</text>
              </svg>
            </div>
            <div class="emp-status-list">
              <div v-for="item in empStatusItems" :key="item.label" class="emp-status-item">
                <div class="esi-left">
                  <span class="esi-dot" :style="{ background: item.color }"></span>
                  <div>
                    <div class="esi-label">{{ item.label }}</div>
                    <div class="esi-track">
                      <div class="esi-fill" :style="{ width: item.pct + '%', background: item.color }"></div>
                    </div>
                  </div>
                </div>
                <div class="esi-val" :style="{ color: item.color }">{{ item.val }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Bottom Row -->
    <div class="bottom-row">

      <!-- Retards urgents -->
      <div class="card retards-card anim-slide d3">
        <div class="card-header">
          <span class="card-title">
            ⚠️ Retards urgents
            <span v-if="retards.length > 0" class="badge badge-danger" style="margin-left:0.4rem">{{ retards.length }}</span>
          </span>
          <router-link to="/retards" class="card-link">Tout voir →</router-link>
        </div>

        <div v-if="loadingR" class="loading-state" style="padding:2rem">
          <div class="spinner-sm"></div>
          <span class="loading-text" style="font-size:0.8rem">Chargement...</span>
        </div>

        <div v-else-if="retards.length === 0" class="no-retard-state">
          <span>✅</span>
          <span>Aucun retard — tout est à jour !</span>
        </div>

        <div v-else class="retard-list-mini">
          <div v-for="r in retards.slice(0, 5)" :key="r.id" class="rlm-item">
            <div class="rlm-badge">{{ r.jours_retard }}j</div>
            <div class="rlm-info">
              <div class="rlm-titre">{{ r.livre?.titre || 'Livre #' + r.livre_id }}</div>
              <div class="rlm-user">
                {{ r.utilisateur ? r.utilisateur.prenom + ' ' + r.utilisateur.nom : 'Membre #' + r.utilisateur_id }}
              </div>
            </div>
            <button class="btn btn-success btn-sm" @click="retourner(r)">✅ Retour</button>
          </div>
          <div v-if="retards.length > 5" class="rlm-more">
            <router-link to="/retards">+ {{ retards.length - 5 }} autres retards →</router-link>
          </div>
        </div>
      </div>

      <!-- Accès rapide + services -->
      <div class="right-col">

        <!-- Quick actions -->
        <div class="card anim-slide d4">
          <div class="card-header">
            <span class="card-title">🚀 Accès rapide</span>
          </div>
          <div class="qa-grid">
            <router-link to="/livres" class="qa-card qa-blue">
              <div class="qa-icon">📖</div>
              <div class="qa-label">Livres</div>
              <div class="qa-count">{{ stats.livres.total }}</div>
            </router-link>
            <router-link to="/utilisateurs" class="qa-card qa-green">
              <div class="qa-icon">👥</div>
              <div class="qa-label">Membres</div>
              <div class="qa-count">{{ stats.users.total }}</div>
            </router-link>
            <router-link to="/emprunts" class="qa-card qa-amber">
              <div class="qa-icon">🔄</div>
              <div class="qa-label">Emprunts</div>
              <div class="qa-count">{{ stats.emprunts.enCours }}</div>
            </router-link>
            <router-link to="/retards" class="qa-card qa-red">
              <div class="qa-icon">⚠️</div>
              <div class="qa-label">Retards</div>
              <div class="qa-count">{{ retards.length }}</div>
            </router-link>
          </div>
        </div>

        <!-- Services health -->
        <div class="card anim-slide d5">
          <div class="card-header">
            <span class="card-title">⚡ État des services</span>
            <button class="btn btn-ghost btn-sm" @click="checkServices">🔄 Vérifier</button>
          </div>
          <div class="services-list">
            <div v-for="svc in services" :key="svc.name" class="svc-item">
              <div class="svc-indicator" :class="svc.ok ? 'svc-ok' : svc.checking ? 'svc-checking' : 'svc-ko'">
                <span v-if="svc.checking" class="spinner-sm"></span>
              </div>
              <div class="svc-info">
                <div class="svc-name">{{ svc.name }}</div>
                <div class="svc-url">localhost:{{ svc.port }}/docs</div>
              </div>
              <div class="svc-status" :class="svc.ok ? 'status-ok' : svc.checking ? 'status-checking' : 'status-ko'">
                {{ svc.checking ? 'Test...' : svc.ok ? 'En ligne' : 'Hors ligne' }}
              </div>
              <div class="svc-latency" v-if="svc.ok && svc.latency">{{ svc.latency }}ms</div>
            </div>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'
import { empruntsApi } from '../services/api'

const LIVRES_URL  = '/api-livres'
const USERS_URL   = '/api-utilisateurs'
const EMP_URL     = '/api-emprunts'

const statsReady  = ref(false)
const loadingR    = ref(true)
const retards     = ref([])

const stats = ref({
  livres:   { total: 0, disponibles: 0, empruntes: 0 },
  users:    { total: 0, etudiants: 0, professeurs: 0, personnel: 0 },
  emprunts: { total: 0, enCours: 0, retours: 0, retards: 0 },
})

const services = ref([
  { name: 'Service Livres',        port: 8001, url: LIVRES_URL,  ok: false, checking: true, latency: null },
  { name: 'Service Utilisateurs',  port: 8002, url: USERS_URL,   ok: false, checking: true, latency: null },
  { name: 'Service Emprunts',      port: 8003, url: EMP_URL,     ok: false, checking: true, latency: null },
])

// ── Computed ─────────────────────────────────────────────────────────────────
const total = computed(() => stats.value.livres.total)

const kpis = computed(() => {
  const l = stats.value.livres, u = stats.value.users, e = stats.value.emprunts
  const lTotal = Math.max(l.total, 1)
  return [
    { icon:'📚', label:'Total livres',    val: l.total,     detail: `${l.disponibles} disponibles · ${l.empruntes} empruntés`, color:'#3b82f6', bg:'#dbeafe', pct: Math.round(l.disponibles/lTotal*100), trend: '📚', trendUp: false },
    { icon:'✅', label:'Disponibles',     val: l.disponibles, detail: `${Math.round(l.disponibles/lTotal*100)}% du catalogue`,  color:'#10b981', bg:'#d1fae5', pct: Math.round(l.disponibles/lTotal*100), trend: `${Math.round(l.disponibles/lTotal*100)}%`, trendUp: true },
    { icon:'👥', label:'Membres inscrits',val: u.total,     detail: `${u.etudiants} étudiants · ${u.professeurs} profs`,       color:'#8b5cf6', bg:'#ede9fe', pct: Math.min(u.total * 5, 100),            trend: '👥', trendUp: false },
    { icon:'⚠️', label:'En retard',      val: e.retards,   detail: e.retards === 0 ? 'Aucun retard ✅' : 'Action requise !', color:'#ef4444', bg:'#fee2e2', pct: Math.round(e.retards/Math.max(e.enCours,1)*100), trend: e.retards > 0 ? '!' : '✅', trendUp: e.retards > 0 },
  ]
})

const donutCirc = computed(() => 2 * Math.PI * 60)
const donutDispos = computed(() => {
  const pct = stats.value.livres.disponibles / Math.max(stats.value.livres.total, 1)
  return pct * donutCirc.value
})
const donutEmpruntes = computed(() => {
  const pct = stats.value.livres.empruntes / Math.max(stats.value.livres.total, 1)
  return pct * donutCirc.value
})
const donutDispoOffset = computed(() => {
  const empPct = stats.value.livres.empruntes / Math.max(stats.value.livres.total, 1)
  return -(empPct * donutCirc.value) + donutCirc.value * 0.25
})

const livreLegend = computed(() => {
  const t = Math.max(stats.value.livres.total, 1)
  return [
    { label: 'Disponibles', val: stats.value.livres.disponibles, color: '#10b981', pct: Math.round(stats.value.livres.disponibles/t*100) },
    { label: 'Empruntés',   val: stats.value.livres.empruntes,   color: '#ef4444', pct: Math.round(stats.value.livres.empruntes/t*100) },
  ]
})

const totalUsers = computed(() => Math.max(stats.value.users.total, 1))
const userTypes = computed(() => [
  { emoji:'🎓', label:'Étudiants',           short:'Étu.', val: stats.value.users.etudiants,   color:'#3b82f6', grad:'linear-gradient(90deg,#3b82f6,#60a5fa)', pct: Math.round(stats.value.users.etudiants/totalUsers.value*100) },
  { emoji:'👨‍🏫', label:'Professeurs',         short:'Prof.',val: stats.value.users.professeurs,  color:'#f59e0b', grad:'linear-gradient(90deg,#f59e0b,#fbbf24)', pct: Math.round(stats.value.users.professeurs/totalUsers.value*100) },
  { emoji:'🏢', label:'Personnel admin.',     short:'Admin',val: stats.value.users.personnel,    color:'#8b5cf6', grad:'linear-gradient(90deg,#8b5cf6,#a78bfa)', pct: Math.round(stats.value.users.personnel/totalUsers.value*100) },
])

const totalEmp = computed(() => Math.max(stats.value.emprunts.total, 1))
const empStatusItems = computed(() => [
  { label:'En cours',  val: stats.value.emprunts.enCours, color:'#3b82f6', pct: Math.round(stats.value.emprunts.enCours/totalEmp.value*100) },
  { label:'Retournés', val: stats.value.emprunts.retours, color:'#10b981', pct: Math.round(stats.value.emprunts.retours/totalEmp.value*100) },
  { label:'En retard', val: stats.value.emprunts.retards, color:'#ef4444', pct: Math.round(stats.value.emprunts.retards/totalEmp.value*100) },
])

function empRing(val) {
  return (val / Math.max(stats.value.emprunts.total, 1)) * 2 * Math.PI * 38
}

// ── Data ──────────────────────────────────────────────────────────────────────
async function checkServices() {
  services.value.forEach(s => { s.checking = true; s.ok = false; s.latency = null })
  await Promise.allSettled(services.value.map(async svc => {
    const t0 = Date.now()
    try {
      const r = await axios.get(`${svc.url}/health`, { timeout: 4000 })
      svc.ok = r.status === 200
      svc.latency = Date.now() - t0
    } catch { svc.ok = false }
    finally { svc.checking = false }
  }))
}

async function loadStats() {
  const [l, u, e, r] = await Promise.allSettled([
    axios.get(`${LIVRES_URL}/livres`),
    axios.get(`${USERS_URL}/utilisateurs`),
    axios.get(`${EMP_URL}/emprunts`),
    axios.get(`${EMP_URL}/emprunts/retards`),
  ])

  if (l.status === 'fulfilled') {
    const livres = l.value.data
    stats.value.livres.total       = livres.length
    stats.value.livres.disponibles = livres.filter(x => x.disponible).length
    stats.value.livres.empruntes   = livres.filter(x => !x.disponible).length
  }
  if (u.status === 'fulfilled') {
    const users = u.value.data
    stats.value.users.total       = users.length
    stats.value.users.etudiants   = users.filter(x => x.type_membre === 'etudiant').length
    stats.value.users.professeurs = users.filter(x => x.type_membre === 'professeur').length
    stats.value.users.personnel   = users.filter(x => x.type_membre === 'personnel_administratif').length
  }
  if (e.status === 'fulfilled') {
    const emp = e.value.data
    stats.value.emprunts.total   = emp.length
    stats.value.emprunts.enCours = emp.filter(x => !x.retourne).length
    stats.value.emprunts.retours = emp.filter(x => x.retourne).length
  }
  if (r.status === 'fulfilled') {
    retards.value = r.value.data
    stats.value.emprunts.retards = retards.value.length
  }
  statsReady.value = true
  loadingR.value   = false
}

async function retourner(e) {
  if (!confirm(`Confirmer le retour de "${e.livre?.titre || 'ce livre'}" ?`)) return
  try { await empruntsApi.retourner(e.id); await loadStats() }
  catch { alert('Erreur lors du retour.') }
}

onMounted(async () => {
  await Promise.all([loadStats(), checkServices()])
})
</script>

<style scoped>
/* Welcome Banner */
.welcome-banner{
  background:linear-gradient(135deg,#0a2540 0%,#1a3a5c 55%,#234e72 100%);
  border-radius:18px;padding:1.8rem 2.2rem;
  display:flex;align-items:center;justify-content:space-between;
  color:white;margin-bottom:1.4rem;
  box-shadow:0 8px 32px rgba(10,37,64,0.28);
  position:relative;overflow:hidden;
}
.welcome-banner::before{
  content:'';position:absolute;right:-60px;top:-60px;
  width:240px;height:240px;
  background:radial-gradient(circle,rgba(245,158,11,0.15) 0%,transparent 70%);
}
.wb-greeting{font-size:0.82rem;color:rgba(255,255,255,0.55);font-weight:500;margin-bottom:0.2rem}
.wb-title{font-size:1.5rem;font-weight:800;letter-spacing:-0.03em;margin-bottom:0.25rem}
.wb-sub{font-size:0.76rem;color:rgba(255,255,255,0.45)}
.wb-stat{text-align:right}
.wb-stat-val{font-size:3rem;font-weight:900;letter-spacing:-0.04em;line-height:1;color:#fbbf24}
.wb-stat-lbl{font-size:0.74rem;color:rgba(255,255,255,0.5);margin-top:0.1rem}

/* KPI Row */
.kpi-row{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-bottom:1.4rem}
.kpi-card{
  background:var(--c-surface);border-radius:14px;
  border:1px solid var(--c-border);
  padding:1.3rem;box-shadow:var(--shadow);
  transition:all 0.2s cubic-bezier(0.4,0,0.2,1);
  position:relative;overflow:hidden;
}
.kpi-card::before{
  content:'';position:absolute;top:0;left:0;right:0;height:3px;
  background:var(--kpi-color);border-radius:14px 14px 0 0;
}
.kpi-card:hover{transform:translateY(-3px);box-shadow:var(--shadow-lg)}
.kpi-top{display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:0.85rem}
.kpi-icon-wrap{
  width:38px;height:38px;border-radius:10px;
  background:var(--kpi-bg);
  display:flex;align-items:center;justify-content:center;font-size:1.1rem;
}
.kpi-trend{
  font-size:0.7rem;font-weight:700;padding:0.18rem 0.5rem;
  border-radius:99px;border:1.5px solid var(--kpi-color);
  color:var(--kpi-color);
}
.trend-up{background:var(--c-danger-bg);border-color:var(--c-danger)!important;color:var(--c-danger)!important}
.kpi-val{font-size:2.1rem;font-weight:900;color:var(--c-navy);letter-spacing:-0.04em;line-height:1}
.kpi-label{font-size:0.8rem;font-weight:600;color:var(--c-muted);margin-top:0.2rem}
.kpi-detail{font-size:0.72rem;color:var(--c-muted-2);margin-top:0.25rem;margin-bottom:0.9rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kpi-bar-wrap{height:4px;background:var(--c-border-2);border-radius:99px;overflow:hidden}
.kpi-bar{height:100%;border-radius:99px;transition:width 1s ease}

/* Charts Row */
.charts-row{display:grid;grid-template-columns:repeat(3,1fr);gap:1.1rem;margin-bottom:1.4rem}
.chart-card .card-body{padding:1.1rem 1.4rem}

/* Donut */
.donut-container{display:flex;flex-direction:column;align-items:center;gap:1rem}
.donut-svg{width:160px;height:160px}
.donut-legend{width:100%;display:flex;flex-direction:column;gap:0.6rem}
.dl-item{display:flex;align-items:center;gap:0.5rem;font-size:0.82rem}
.dl-dot{width:10px;height:10px;border-radius:50%;flex-shrink:0}
.dl-label{flex:1;color:var(--c-text-2);font-weight:500}
.dl-val{font-weight:800;color:var(--c-navy)}
.dl-pct{color:var(--c-muted);font-size:0.75rem}

/* Bar chart */
.bar-chart-wrap{display:flex;flex-direction:column;gap:1rem;margin-bottom:1.1rem}
.bar-row{display:flex;flex-direction:column;gap:0.3rem}
.bar-label-wrap{display:flex;align-items:center;gap:0.45rem;font-size:0.8rem;margin-bottom:0.1rem}
.bar-emoji{font-size:1rem}
.bar-label{flex:1;color:var(--c-text-2);font-weight:500}
.bar-num{font-weight:800;color:var(--c-navy)}
.bar-track{height:8px;background:var(--c-border-2);border-radius:99px;overflow:visible;position:relative}
.bar-fill{height:100%;border-radius:99px;transition:width 1s ease;position:relative}
.bar-pct{position:absolute;right:0;top:-16px;font-size:0.7rem;color:var(--c-muted);font-weight:600}
.user-pills{display:flex;gap:0.6rem}
.user-pill{flex:1;background:var(--c-bg);border-radius:10px;padding:0.7rem;text-align:center;border:1px solid var(--c-border);transition:all 0.2s}
.user-pill:hover{background:rgba(0,0,0,0.03)}
.up-val{display:block;font-size:1.4rem;font-weight:900;color:var(--pc)}
.up-lab{display:block;font-size:0.68rem;color:var(--c-muted);font-weight:600;margin-top:0.1rem}

/* Emprunts ring */
.emp-chart{display:flex;align-items:center;gap:1.2rem}
.emp-ring-wrap{flex-shrink:0}
.emp-ring-svg{width:110px;height:110px}
.emp-status-list{flex:1;display:flex;flex-direction:column;gap:0.85rem}
.emp-status-item{display:flex;align-items:center;justify-content:space-between;gap:0.7rem}
.esi-left{display:flex;align-items:center;gap:0.55rem;flex:1}
.esi-dot{width:9px;height:9px;border-radius:50%;flex-shrink:0}
.esi-label{font-size:0.8rem;color:var(--c-text-2);font-weight:500;margin-bottom:0.25rem}
.esi-track{height:5px;background:var(--c-border-2);border-radius:99px;overflow:hidden;width:100px}
.esi-fill{height:100%;border-radius:99px;transition:width 1s ease}
.esi-val{font-size:1.1rem;font-weight:800;min-width:28px;text-align:right}

/* Bottom row */
.bottom-row{display:grid;grid-template-columns:1fr 420px;gap:1.1rem}
.right-col{display:flex;flex-direction:column;gap:1.1rem}

/* Retards mini list */
.no-retard-state{display:flex;align-items:center;gap:0.6rem;padding:1.3rem 1.4rem;color:var(--c-success);font-size:0.85rem;font-weight:600}
.retard-list-mini{padding:0.4rem 0}
.rlm-item{display:flex;align-items:center;gap:0.8rem;padding:0.75rem 1.4rem;border-bottom:1px solid var(--c-border-2);transition:background 0.15s}
.rlm-item:hover{background:#fff8f8}
.rlm-item:last-of-type{border-bottom:none}
.rlm-badge{background:linear-gradient(135deg,#ef4444,#f87171);color:white;font-size:0.7rem;font-weight:800;padding:0.18rem 0.5rem;border-radius:6px;min-width:36px;text-align:center;flex-shrink:0}
.rlm-info{flex:1;min-width:0}
.rlm-titre{font-size:0.85rem;font-weight:600;color:var(--c-navy);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rlm-user{font-size:0.75rem;color:var(--c-muted)}
.rlm-more{padding:0.7rem 1.4rem;font-size:0.78rem;color:var(--c-muted)}
.rlm-more a{color:var(--c-teal-soft);font-weight:600}

/* Quick actions */
.qa-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:0.75rem;padding:1rem 1.2rem}
.qa-card{display:flex;flex-direction:column;align-items:center;gap:0.3rem;padding:0.9rem 0.5rem;border-radius:12px;text-align:center;text-decoration:none;transition:all 0.2s;border:1.5px solid transparent}
.qa-card:hover{transform:translateY(-3px);border-color:currentColor}
.qa-icon{font-size:1.5rem}
.qa-label{font-size:0.72rem;font-weight:700;opacity:0.8}
.qa-count{font-size:1.2rem;font-weight:900}
.qa-blue{background:#dbeafe;color:#1d4ed8}.qa-blue:hover{background:#bfdbfe}
.qa-green{background:#d1fae5;color:#065f46}.qa-green:hover{background:#a7f3d0}
.qa-amber{background:#fef3c7;color:#92400e}.qa-amber:hover{background:#fde68a}
.qa-red{background:#fee2e2;color:#991b1b}.qa-red:hover{background:#fecaca}

/* Services */
.services-list{padding:0.5rem 0}
.svc-item{display:flex;align-items:center;gap:0.75rem;padding:0.65rem 1.4rem;border-bottom:1px solid var(--c-border-2);transition:background 0.15s}
.svc-item:hover{background:var(--c-bg)}
.svc-item:last-child{border-bottom:none}
.svc-indicator{width:12px;height:12px;border-radius:50%;flex-shrink:0;display:flex;align-items:center;justify-content:center}
.svc-ok{background:#10b981;box-shadow:0 0 8px rgba(16,185,129,0.5);animation:pulseGreen 2s infinite}
.svc-ko{background:#ef4444}
.svc-checking{background:var(--c-border-2)}
@keyframes pulseGreen{0%,100%{box-shadow:0 0 0 0 rgba(16,185,129,0.5)}50%{box-shadow:0 0 0 5px rgba(16,185,129,0)}}
.svc-name{font-size:0.82rem;font-weight:600;color:var(--c-navy);flex:1}
.svc-url{font-size:0.7rem;color:var(--c-muted)}
.svc-info{flex:1}
.svc-status{font-size:0.7rem;font-weight:700;padding:0.15rem 0.55rem;border-radius:99px}
.status-ok{background:var(--c-success-bg);color:var(--c-success)}
.status-ko{background:var(--c-danger-bg);color:var(--c-danger)}
.status-checking{background:var(--c-border-2);color:var(--c-muted)}
.svc-latency{font-size:0.68rem;color:var(--c-muted-2);min-width:36px;text-align:right}

/* Responsive */
@media(max-width:1200px){
  .kpi-row{grid-template-columns:repeat(2,1fr)}
  .charts-row{grid-template-columns:repeat(2,1fr)}
  .bottom-row{grid-template-columns:1fr}
}
@media(max-width:760px){
  .kpi-row{grid-template-columns:repeat(2,1fr)}
  .charts-row{grid-template-columns:1fr}
  .qa-grid{grid-template-columns:repeat(2,1fr)}
  .wb-stat{display:none}
}
</style>
