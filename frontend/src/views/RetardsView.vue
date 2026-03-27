<template>
  <div>
    <!-- Alert banner -->
    <div v-if="!loading && retards.length > 0" class="retard-alert anim-slide d1">
      <div class="ra-left">
        <span class="ra-icon">⚠️</span>
        <div>
          <div class="ra-title">{{ retards.length }} emprunt{{ retards.length > 1 ? 's' : '' }} en retard</div>
          <div class="ra-sub">Veuillez contacter les emprunteurs pour récupérer les livres</div>
        </div>
      </div>
      <div class="ra-right">
        <div class="ra-big">{{ maxRetard }}</div>
        <div class="ra-big-lab">jours max.</div>
      </div>
    </div>

    <div class="page-header anim-slide d2">
      <div>
        <div class="page-title">⚠️ Livres en retard</div>
        <div class="page-sub">Détection automatique des emprunts non rendus après la date limite</div>
      </div>
      <div class="page-actions">
        <button class="btn btn-ghost" @click="fetchRetards">
          🔄 Actualiser
        </button>
      </div>
    </div>

    <div v-if="loading" class="loading-state anim-slide d3">
      <div class="spinner"></div>
      <span class="loading-text">Analyse des retards en cours...</span>
    </div>

    <div v-else-if="retards.length === 0" class="empty-ok anim-slide d3">
      <div class="ok-icon">✅</div>
      <div class="ok-title">Aucun retard détecté !</div>
      <div class="ok-sub">Tous les emprunts en cours sont dans les délais. Excellent !</div>
    </div>

    <div v-else class="retard-grid anim-slide d3">
      <div v-for="(r, i) in retards" :key="r.id"
           class="retard-card"
           :style="{ animationDelay: (i * 0.06) + 's' }">
        <div class="retard-header">
          <div class="retard-days">
            <span class="num">{{ r.jours_retard }}</span>
            <span class="lbl">jours de retard</span>
          </div>
          <button class="btn btn-success btn-sm" @click="retourner(r)">✅ Marquer retourné</button>
        </div>
        <div class="retard-body">
          <div class="retard-row">
            <span class="retard-lbl">📖 Livre</span>
            <span class="retard-val"><strong>{{ r.livre?.titre || 'Livre #' + r.livre_id }}</strong></span>
          </div>
          <div class="retard-row" v-if="r.livre?.auteur">
            <span class="retard-lbl">✍️ Auteur</span>
            <span class="retard-val">{{ r.livre.auteur }}</span>
          </div>
          <div class="retard-row">
            <span class="retard-lbl">👤 Emprunteur</span>
            <span class="retard-val">
              {{ r.utilisateur ? r.utilisateur.prenom + ' ' + r.utilisateur.nom : 'Membre #' + r.utilisateur_id }}
            </span>
          </div>
          <div class="retard-row" v-if="r.utilisateur?.email">
            <span class="retard-lbl">📧 Email</span>
            <a :href="'mailto:' + r.utilisateur.email + '?subject=Retard%20bibliothèque%20DIT&body=Bonjour ' + r.utilisateur.prenom + ',' + '%0A%0AVous avez un livre en retard : ' + (r.livre?.titre || '') + '.%0AVeuillez le retourner dès que possible.%0A%0ACordialement,%0ABibliothèque DIT'"
               class="email-link">
              {{ r.utilisateur.email }}
            </a>
          </div>
          <div class="retard-row">
            <span class="retard-lbl">📅 Emprunté le</span>
            <span class="retard-val">{{ fmtDate(r.date_emprunt) }}</span>
          </div>
          <div class="retard-row">
            <span class="retard-lbl">⏰ Date limite</span>
            <span class="retard-val date-late">{{ fmtDate(r.date_retour_prevue) }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { empruntsApi } from '../services/api'

const retards = ref([])
const loading = ref(true)

const maxRetard = computed(() =>
  retards.value.length ? Math.max(...retards.value.map(r => r.jours_retard || 0)) : 0
)

function fmtDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('fr-FR', { day:'2-digit', month:'long', year:'numeric' })
}

async function fetchRetards() {
  loading.value = true
  try { retards.value = (await empruntsApi.retards()).data }
  catch { retards.value = [] }
  finally { loading.value = false }
}

async function retourner(r) {
  if (!confirm(`Confirmer le retour de "${r.livre?.titre || 'ce livre'}" ?`)) return
  try { await empruntsApi.retourner(r.id); await fetchRetards() }
  catch { alert('Erreur lors du retour.') }
}

onMounted(fetchRetards)
</script>

<style scoped>
/* Alert banner */
.retard-alert{
  background:linear-gradient(135deg,#7f1d1d,#991b1b,#b91c1c);
  border-radius:16px;padding:1.3rem 1.8rem;
  display:flex;align-items:center;justify-content:space-between;
  color:white;margin-bottom:1.4rem;
  box-shadow:0 8px 28px rgba(239,68,68,0.3);
}
.ra-left{display:flex;align-items:center;gap:1rem}
.ra-icon{font-size:2rem}
.ra-title{font-size:1rem;font-weight:800}
.ra-sub{font-size:0.78rem;color:rgba(255,255,255,0.65);margin-top:0.15rem}
.ra-big{font-size:3rem;font-weight:900;line-height:1;text-align:right;color:#fca5a5}
.ra-big-lab{font-size:0.72rem;color:rgba(255,255,255,0.55);text-align:right}

/* Empty ok */
.empty-ok{
  display:flex;flex-direction:column;align-items:center;justify-content:center;
  padding:4rem 2rem;text-align:center;gap:0.7rem;
  background:var(--c-surface);border-radius:var(--radius-lg);
  border:1px solid var(--c-border);box-shadow:var(--shadow);
}
.ok-icon{font-size:4rem}
.ok-title{font-size:1.2rem;font-weight:800;color:var(--c-success)}
.ok-sub{font-size:0.84rem;color:var(--c-muted);max-width:360px}

/* Retard card overrides */
.retard-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:1.1rem}
.retard-card{animation:slideUp 0.35s cubic-bezier(0.4,0,0.2,1) forwards;opacity:0}
@keyframes slideUp{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}

.email-link{color:#60a5fa;font-weight:500;font-size:0.82rem}
.email-link:hover{text-decoration:underline}
.date-late{color:var(--c-danger);font-weight:700}
</style>
