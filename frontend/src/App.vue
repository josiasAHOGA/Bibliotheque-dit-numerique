<template>
  <div class="app-layout">

    <!-- Sidebar -->
    <aside class="sidebar" :class="{ open: sidebarOpen }">
      <div class="sidebar-brand">
        <div class="brand-icon">📚</div>
        <div class="brand-text">
          <div class="brand-name">BiblioDIT</div>
          <div class="brand-sub">Groupe 2 · Master 1 IA · DIT</div>
        </div>
      </div>

      <nav class="sidebar-nav">
        <div class="nav-section">Principal</div>

        <router-link to="/" class="nav-item" active-class="active" exact>
          <span class="nav-icon">🏠</span>
          <span>Tableau de bord</span>
        </router-link>

        <div class="nav-section">Bibliothèque</div>

        <router-link to="/livres" class="nav-item" active-class="active">
          <span class="nav-icon">📖</span>
          <span>Livres</span>
        </router-link>

        <router-link to="/utilisateurs" class="nav-item" active-class="active">
          <span class="nav-icon">👥</span>
          <span>Utilisateurs</span>
        </router-link>

        <router-link to="/emprunts" class="nav-item" active-class="active">
          <span class="nav-icon">🔄</span>
          <span>Emprunts</span>
        </router-link>

        <router-link to="/retards" class="nav-item" active-class="active">
          <span class="nav-icon">⚠️</span>
          <span>Retards</span>
          <span v-if="retardCount > 0" class="nav-badge">{{ retardCount }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <div class="user-card">
          <div class="user-avatar">G2</div>
          <div>
            <div class="user-name">Groupe 2</div>
            <div class="user-role">Admin Bibliothèque</div>
          </div>
        </div>
      </div>
    </aside>

    <!-- Main -->
    <div class="main-area">
      <header class="topbar">
        <div class="topbar-left">
          <button class="topbar-btn" @click="sidebarOpen = !sidebarOpen" style="display:none">☰</button>
          <div class="topbar-crumb">
            <span>BiblioDIT</span>
            <span class="sep">/</span>
          </div>
          <div class="topbar-title">{{ routeTitle }}</div>
        </div>
        <div class="topbar-right">
          <div class="topbar-date">📅 {{ today }}</div>
          <button class="topbar-btn" :class="{ spinning: refreshing }" @click="refreshPage" data-tip="Actualiser">
            🔄
          </button>
        </div>
      </header>

      <main class="page-content">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" @retard-count="setRetardCount" />
          </transition>
        </router-view>
      </main>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const sidebarOpen = ref(false)
const refreshing  = ref(false)
const retardCount = ref(0)

const titles = {
  Dashboard:    'Tableau de bord',
  Livres:       'Gestion des Livres',
  Utilisateurs: 'Gestion des Utilisateurs',
  Emprunts:     'Gestion des Emprunts',
  Retards:      'Livres en Retard',
}
const routeTitle = computed(() => titles[route.name] || 'Bibliothèque Numérique')

const today = computed(() =>
  new Date().toLocaleDateString('fr-FR', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' })
)

function setRetardCount(n) { retardCount.value = n }

function refreshPage() {
  refreshing.value = true
  setTimeout(() => { refreshing.value = false; window.location.reload() }, 800)
}

async function fetchRetardCount() {
  try {
    const r = await axios.get('/api-emprunts/emprunts/retards', { timeout: 3000 })
    retardCount.value = r.data.length
  } catch { retardCount.value = 0 }
}

onMounted(fetchRetardCount)
</script>

<style>
.page-enter-active, .page-leave-active { transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1); }
.page-enter-from { opacity: 0; transform: translateY(8px); }
.page-leave-to  { opacity: 0; transform: translateY(-8px); }
</style>
