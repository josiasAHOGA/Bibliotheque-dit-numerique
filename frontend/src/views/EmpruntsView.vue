<template>
  <div>
    <div class="stats-strip anim-slide d1">
      <div class="ss-item" v-for="s in statStrip" :key="s.label" :style="{ '--ss-c': s.color }">
        <div class="ss-icon">{{ s.icon }}</div>
        <div><div class="ss-val">{{ s.val }}</div><div class="ss-label">{{ s.label }}</div></div>
      </div>
    </div>

    <div class="page-header anim-slide d2">
      <div>
        <div class="page-title">🔄 Gestion des emprunts</div>
        <div class="page-sub">Suivez et gérez tous les prêts de la bibliothèque</div>
      </div>
      <div class="page-actions">
        <div class="filter-tabs">
          <button v-for="f in filtres" :key="f.key"
            :class="['filter-tab', { active: filtre === f.key }]"
            @click="setFiltre(f.key)">
            {{ f.label }}
          </button>
        </div>
        <button class="btn btn-gold" @click="openModal()">➕ Nouvel emprunt</button>
      </div>
    </div>

    <div class="anim-slide d3">
      <div v-if="loading" class="loading-state">
        <div class="spinner"></div><span class="loading-text">Chargement des emprunts...</span>
      </div>
      <div v-else-if="emprunts.length === 0" class="empty-state">
        <div class="empty-icon">🔄</div>
        <div class="empty-title">Aucun emprunt</div>
        <div class="empty-desc">Aucun emprunt ne correspond au filtre sélectionné.</div>
      </div>
      <div v-else class="table-wrap">
        <table>
          <thead>
            <tr><th>#</th><th>Membre</th><th>Livre</th><th>Emprunté le</th><th>Date limite</th><th>Retour réel</th><th>Statut</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-for="e in emprunts" :key="e.id" :class="{ 'row-late': e.en_retard && !e.retourne }">
              <td><span class="row-id">#{{ e.id }}</span></td>
              <td>
                <div class="emp-member">
                  <div class="mini-avatar">{{ memberInitials(e.utilisateur) }}</div>
                  <div>
                    <div class="emp-name">{{ e.utilisateur ? e.utilisateur.prenom + ' ' + e.utilisateur.nom : '#' + e.utilisateur_id }}</div>
                    <div class="emp-sub" v-if="e.utilisateur">{{ e.utilisateur.matricule }}</div>
                  </div>
                </div>
              </td>
              <td>
                <div class="emp-livre">{{ e.livre ? e.livre.titre : '#' + e.livre_id }}</div>
                <div class="emp-sub" v-if="e.livre">{{ e.livre.auteur }}</div>
              </td>
              <td>{{ fmtDate(e.date_emprunt) }}</td>
              <td>
                <span :class="e.en_retard && !e.retourne ? 'date-late' : 'date-normal'">
                  {{ fmtDate(e.date_retour_prevue) }}
                </span>
              </td>
              <td>{{ e.date_retour_reelle ? fmtDate(e.date_retour_reelle) : '—' }}</td>
              <td>
                <span v-if="e.retourne && e.en_retard" class="badge badge-warning">Rendu en retard</span>
                <span v-else-if="e.retourne" class="badge badge-success">✅ Rendu à temps</span>
                <span v-else-if="e.en_retard" class="badge badge-danger">⚠️ Retard {{ e.jours_retard }}j</span>
                <span v-else class="badge badge-info">🔄 En cours</span>
              </td>
              <td>
                <button v-if="!e.retourne" class="btn btn-success btn-sm" @click="retourner(e)">✅ Retour</button>
                <span v-else class="badge badge-muted">—</span>
              </td>
            </tr>
          </tbody>
        </table>
        <div class="table-footer">{{ emprunts.length }} emprunt{{ emprunts.length > 1 ? 's' : '' }}</div>
      </div>
    </div>

    <!-- Modal -->
    <div class="modal-backdrop" v-if="showModal" @click.self="showModal = false">
      <div class="modal-box">
        <div class="modal-head">
          <div class="modal-head-title">📚 Enregistrer un emprunt</div>
          <button class="modal-close" @click="showModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div v-if="erreur" class="alert alert-danger">⚠️ {{ erreur }}</div>
          <div class="form-grid">
            <div class="form-group" style="grid-column:1/-1">
              <label class="form-label">Livre disponible *</label>
              <select class="form-control" v-model="form.livre_id">
                <option value="">— Sélectionner un livre —</option>
                <option v-for="l in livresDispos" :key="l.id" :value="l.id">
                  📖 {{ l.titre }} — {{ l.auteur }}
                </option>
              </select>
            </div>
            <div class="form-group" style="grid-column:1/-1">
              <label class="form-label">Membre *</label>
              <select class="form-control" v-model="form.utilisateur_id">
                <option value="">— Sélectionner un membre —</option>
                <option v-for="u in allUsers" :key="u.id" :value="u.id">
                  👤 {{ u.prenom }} {{ u.nom }} · {{ typeLabel(u.type_membre) }}
                </option>
              </select>
            </div>
            <div class="form-group" style="grid-column:1/-1">
              <label class="form-label">Date de retour prévue *</label>
              <input class="form-control" v-model="form.date_retour_prevue" type="date" :min="today" />
            </div>
            <div class="form-group" style="grid-column:1/-1">
              <label class="form-label">Notes (optionnel)</label>
              <textarea class="form-control" v-model="form.notes" rows="2" placeholder="Remarques éventuelles..."></textarea>
            </div>
          </div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button class="btn btn-gold" @click="emprunter" :disabled="saving">
            <span v-if="saving" class="spinner-sm"></span>
            {{ saving ? 'Enregistrement...' : 'Enregistrer l\'emprunt' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { empruntsApi, livresApi, utilisateursApi } from '../services/api'

const emprunts     = ref([])
const livresDispos = ref([])
const allUsers     = ref([])
const loading      = ref(true)
const showModal    = ref(false)
const saving       = ref(false)
const erreur       = ref('')
const filtre       = ref('tous')

const filtres = [
  { key: 'tous',     label: 'Tous' },
  { key: 'en-cours', label: '🔄 En cours' },
]

const today   = new Date().toISOString().split('T')[0]
const defDue  = new Date(Date.now() + 14 * 86400000).toISOString().split('T')[0]
const emptyForm = () => ({ livre_id:'', utilisateur_id:'', date_retour_prevue: defDue, notes:'' })
const form    = ref(emptyForm())

const typeLabels = { etudiant:'Étudiant', professeur:'Professeur', personnel_administratif:'Personnel admin.' }
const typeLabel = t => typeLabels[t] || t

const statStrip = computed(() => [
  { icon:'📋', label:'Total',      val: emprunts.value.length, color:'#0a2540' },
  { icon:'🔄', label:'En cours',   val: emprunts.value.filter(e => !e.retourne).length, color:'#3b82f6' },
  { icon:'✅', label:'Retournés',  val: emprunts.value.filter(e => e.retourne).length,  color:'#10b981' },
  { icon:'⚠️', label:'En retard',  val: emprunts.value.filter(e => e.en_retard && !e.retourne).length, color:'#ef4444' },
])

function fmtDate(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('fr-FR', { day:'2-digit', month:'short', year:'numeric' })
}

function memberInitials(u) {
  if (!u) return '?'
  return ((u.prenom?.[0] || '') + (u.nom?.[0] || '')).toUpperCase()
}

async function setFiltre(f) {
  filtre.value = f; await fetchEmprunts()
}

async function fetchEmprunts() {
  loading.value = true
  try {
    const res = filtre.value === 'en-cours' ? await empruntsApi.enCours() : await empruntsApi.historique()
    emprunts.value = res.data
  } catch { emprunts.value = [] }
  finally { loading.value = false }
}

async function openModal() {
  erreur.value = ''; form.value = emptyForm()
  const [l, u] = await Promise.all([livresApi.lister(), utilisateursApi.lister()])
  livresDispos.value = l.data.filter(x => x.disponible)
  allUsers.value     = u.data.filter(x => x.actif)
  showModal.value = true
}

async function emprunter() {
  if (!form.value.livre_id || !form.value.utilisateur_id || !form.value.date_retour_prevue) {
    erreur.value = 'Livre, membre et date de retour sont obligatoires.'; return
  }
  saving.value = true; erreur.value = ''
  try {
    await empruntsApi.emprunter({ livre_id: form.value.livre_id, utilisateur_id: form.value.utilisateur_id, date_retour_prevue: form.value.date_retour_prevue + 'T23:59:00', notes: form.value.notes })
    showModal.value = false; await fetchEmprunts()
  } catch (e) { erreur.value = e.response?.data?.detail || 'Une erreur est survenue.' }
  finally { saving.value = false }
}

async function retourner(e) {
  if (!confirm(`Confirmer le retour de "${e.livre?.titre || 'ce livre'}" ?`)) return
  try { await empruntsApi.retourner(e.id); await fetchEmprunts() }
  catch { alert('Erreur lors du retour.') }
}

onMounted(fetchEmprunts)
</script>

<style scoped>
.stats-strip{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-bottom:1.4rem}
.ss-item{background:var(--c-surface);border-radius:12px;border:1px solid var(--c-border);padding:1rem 1.2rem;display:flex;align-items:center;gap:0.75rem;box-shadow:var(--shadow);border-top:3px solid var(--ss-c);transition:transform 0.2s}
.ss-item:hover{transform:translateY(-2px)}
.ss-icon{font-size:1.3rem}
.ss-val{font-size:1.7rem;font-weight:900;color:var(--c-navy)}
.ss-label{font-size:0.72rem;color:var(--c-muted);font-weight:500}
.filter-tabs{display:flex;gap:0.3rem;background:var(--c-bg);padding:0.25rem;border-radius:9px;border:1px solid var(--c-border)}
.filter-tab{padding:0.35rem 0.9rem;border-radius:7px;font-size:0.8rem;font-weight:600;color:var(--c-muted);background:transparent;transition:all 0.18s;white-space:nowrap}
.filter-tab.active{background:var(--c-surface);color:var(--c-navy);box-shadow:var(--shadow-sm)}
.emp-member{display:flex;align-items:center;gap:0.6rem}
.mini-avatar{width:30px;height:30px;border-radius:50%;background:linear-gradient(135deg,#3b82f6,#8b5cf6);color:white;display:flex;align-items:center;justify-content:center;font-size:0.65rem;font-weight:800;flex-shrink:0}
.emp-name{font-weight:600;color:var(--c-navy);font-size:0.845rem}
.emp-sub{font-size:0.7rem;color:var(--c-muted);margin-top:1px}
.emp-livre{font-weight:600;color:var(--c-navy);font-size:0.845rem;max-width:160px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.date-late{color:var(--c-danger);font-weight:700;font-size:0.82rem}
.date-normal{font-size:0.82rem;color:var(--c-text-2)}
.row-late td{background:#fff8f8}
.row-id{font-size:0.75rem;color:var(--c-muted);font-weight:600}
.table-footer{padding:0.75rem 1.2rem;font-size:0.75rem;color:var(--c-muted);border-top:1px solid var(--c-border-2);text-align:right}
</style>
