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
        <div class="page-title">👥 Membres de la bibliothèque</div>
        <div class="page-sub">Gérez les étudiants, professeurs et personnels inscrits</div>
      </div>
      <div class="page-actions">
        <select class="select-styled" v-model="filtreType" @change="fetchUsers">
          <option value="">Tous les types</option>
          <option value="etudiant">🎓 Étudiants</option>
          <option value="professeur">👨‍🏫 Professeurs</option>
          <option value="personnel_administratif">🏢 Personnel admin.</option>
        </select>
        <button class="btn btn-primary" @click="openModal()">＋ Inscrire un membre</button>
      </div>
    </div>

    <div class="anim-slide d3">
      <div v-if="loading" class="loading-state">
        <div class="spinner"></div><span class="loading-text">Chargement des membres...</span>
      </div>
      <div v-else-if="users.length === 0" class="empty-state">
        <div class="empty-icon">👤</div>
        <div class="empty-title">Aucun membre trouvé</div>
        <div class="empty-desc">Aucun membre ne correspond à ce filtre.</div>
      </div>
      <div v-else class="table-wrap">
        <table>
          <thead>
            <tr><th>#</th><th>Membre</th><th>Email</th><th>Matricule</th><th>Type</th><th>Statut</th><th>Actions</th></tr>
          </thead>
          <tbody>
            <tr v-for="u in users" :key="u.id">
              <td><span class="row-id">#{{ u.id }}</span></td>
              <td>
                <div class="member-cell">
                  <div class="member-avatar" :style="{ background: typeColor(u.type_membre) }">
                    {{ initiales(u) }}
                  </div>
                  <div>
                    <div class="member-name">{{ u.prenom }} {{ u.nom }}</div>
                    <div class="member-tel" v-if="u.telephone">📞 {{ u.telephone }}</div>
                  </div>
                </div>
              </td>
              <td><a :href="'mailto:' + u.email" class="email-link">{{ u.email }}</a></td>
              <td><code class="isbn-code">{{ u.matricule }}</code></td>
              <td><span :class="typeBadge(u.type_membre)">{{ typeLabel(u.type_membre) }}</span></td>
              <td>
                <span :class="u.actif ? 'badge badge-success' : 'badge badge-muted'">
                  {{ u.actif ? 'Actif' : 'Inactif' }}
                </span>
              </td>
              <td>
                <div class="action-btns">
                  <button class="btn btn-ghost btn-sm" @click="openModal(u)">✏️</button>
                  <button class="btn btn-danger btn-sm" @click="supprimer(u)">🗑️</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
        <div class="table-footer">{{ users.length }} membre{{ users.length > 1 ? 's' : '' }}</div>
      </div>
    </div>

    <div class="modal-backdrop" v-if="showModal" @click.self="showModal = false">
      <div class="modal-box">
        <div class="modal-head">
          <div class="modal-head-title">{{ editing ? '✏️ Modifier le membre' : '➕ Inscrire un membre' }}</div>
          <button class="modal-close" @click="showModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div v-if="erreur" class="alert alert-danger">⚠️ {{ erreur }}</div>
          <div class="form-grid">
            <div class="form-group"><label class="form-label">Nom *</label><input class="form-control" v-model="form.nom" placeholder="Nom de famille" /></div>
            <div class="form-group"><label class="form-label">Prénom *</label><input class="form-control" v-model="form.prenom" placeholder="Prénom" /></div>
            <div class="form-group" style="grid-column:1/-1"><label class="form-label">Email *</label><input class="form-control" v-model="form.email" type="email" placeholder="prenom.nom@dit.sn" /></div>
            <div class="form-group"><label class="form-label">Téléphone</label><input class="form-control" v-model="form.telephone" placeholder="+221 77 000 0000" /></div>
            <div class="form-group"><label class="form-label">Matricule *</label><input class="form-control" v-model="form.matricule" placeholder="DIT-2025-001" /></div>
            <div class="form-group">
              <label class="form-label">Type de membre *</label>
              <select class="form-control" v-model="form.type_membre">
                <option value="etudiant">🎓 Étudiant</option>
                <option value="professeur">👨‍🏫 Professeur</option>
                <option value="personnel_administratif">🏢 Personnel administratif</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label">Statut</label>
              <select class="form-control" v-model="form.actif">
                <option :value="true">✅ Actif</option>
                <option :value="false">⛔ Inactif</option>
              </select>
            </div>
          </div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-ghost" @click="showModal = false">Annuler</button>
          <button class="btn btn-primary" @click="sauvegarder" :disabled="saving">
            <span v-if="saving" class="spinner-sm"></span>
            {{ saving ? 'Enregistrement...' : 'Enregistrer' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { utilisateursApi } from '../services/api'

const users = ref([])
const loading = ref(true)
const showModal = ref(false)
const editing = ref(null)
const saving = ref(false)
const erreur = ref('')
const filtreType = ref('')

const typeLabels = { etudiant:'Étudiant', professeur:'Professeur', personnel_administratif:'Personnel admin.' }
const typeColors  = { etudiant:'#3b82f6', professeur:'#f59e0b', personnel_administratif:'#8b5cf6' }
const typeBadges  = { etudiant:'badge badge-info', professeur:'badge badge-gold', personnel_administratif:'badge badge-purple' }

const typeLabel = t => typeLabels[t] || t
const typeColor = t => typeColors[t] || '#64748b'
const typeBadge = t => typeBadges[t] || 'badge badge-muted'
const initiales = u => ((u.prenom?.[0] || '') + (u.nom?.[0] || '')).toUpperCase()

const statStrip = computed(() => [
  { icon:'👥', label:'Total membres',       val: users.value.length, color:'#8b5cf6' },
  { icon:'🎓', label:'Étudiants',            val: users.value.filter(u => u.type_membre === 'etudiant').length, color:'#3b82f6' },
  { icon:'👨‍🏫', label:'Professeurs',           val: users.value.filter(u => u.type_membre === 'professeur').length, color:'#f59e0b' },
  { icon:'🏢', label:'Personnel admin.',     val: users.value.filter(u => u.type_membre === 'personnel_administratif').length, color:'#8b5cf6' },
  { icon:'✅', label:'Actifs',               val: users.value.filter(u => u.actif).length, color:'#10b981' },
])

const emptyForm = () => ({ nom:'', prenom:'', email:'', telephone:'', matricule:'', type_membre:'etudiant', actif: true })
const form = ref(emptyForm())

async function fetchUsers() {
  loading.value = true
  try {
    const res = filtreType.value ? await utilisateursApi.parType(filtreType.value) : await utilisateursApi.lister()
    users.value = res.data
  } catch { users.value = [] }
  finally { loading.value = false }
}

function openModal(u = null) {
  editing.value = u; erreur.value = ''
  form.value = u ? { ...u } : emptyForm()
  showModal.value = true
}

async function sauvegarder() {
  if (!form.value.nom || !form.value.prenom || !form.value.email || !form.value.matricule) {
    erreur.value = 'Nom, prénom, email et matricule sont obligatoires.'; return
  }
  saving.value = true; erreur.value = ''
  try {
    editing.value ? await utilisateursApi.modifier(editing.value.id, form.value) : await utilisateursApi.inscrire(form.value)
    showModal.value = false; await fetchUsers()
  } catch (e) { erreur.value = e.response?.data?.detail || 'Une erreur est survenue.' }
  finally { saving.value = false }
}

async function supprimer(u) {
  if (!confirm(`Supprimer "${u.prenom} ${u.nom}" ?`)) return
  try { await utilisateursApi.supprimer(u.id); await fetchUsers() }
  catch (e) { alert(e.response?.data?.detail || 'Impossible de supprimer.') }
}

onMounted(fetchUsers)
</script>

<style scoped>
.stats-strip{display:grid;grid-template-columns:repeat(5,1fr);gap:0.85rem;margin-bottom:1.4rem}
.ss-item{background:var(--c-surface);border-radius:12px;border:1px solid var(--c-border);padding:0.9rem 1.1rem;display:flex;align-items:center;gap:0.7rem;box-shadow:var(--shadow);border-top:3px solid var(--ss-c);transition:transform 0.2s}
.ss-item:hover{transform:translateY(-2px)}
.ss-icon{font-size:1.25rem}
.ss-val{font-size:1.6rem;font-weight:900;color:var(--c-navy)}
.ss-label{font-size:0.7rem;color:var(--c-muted);font-weight:500}
.member-cell{display:flex;align-items:center;gap:0.7rem}
.member-avatar{width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:0.72rem;font-weight:800;color:white;flex-shrink:0}
.member-name{font-weight:600;color:var(--c-navy);font-size:0.875rem}
.member-tel{font-size:0.72rem;color:var(--c-muted);margin-top:1px}
.email-link{color:var(--c-teal-soft);font-size:0.82rem}
.email-link:hover{text-decoration:underline}
.isbn-code{font-family:monospace;font-size:0.78rem;background:var(--c-bg);padding:0.15rem 0.5rem;border-radius:5px;color:var(--c-navy-mid)}
.row-id{font-size:0.75rem;color:var(--c-muted);font-weight:600}
.action-btns{display:flex;gap:0.35rem}
.table-footer{padding:0.75rem 1.2rem;font-size:0.75rem;color:var(--c-muted);border-top:1px solid var(--c-border-2);text-align:right}
</style>
