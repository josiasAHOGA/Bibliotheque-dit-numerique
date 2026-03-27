<template>
  <div>
    <!-- Stats strip -->
    <div class="stats-strip anim-slide d1">
      <div class="ss-item" v-for="s in statStrip" :key="s.label" :style="{ '--ss-c': s.color }">
        <div class="ss-icon">{{ s.icon }}</div>
        <div class="ss-val">{{ s.val }}</div>
        <div class="ss-label">{{ s.label }}</div>
      </div>
    </div>

    <!-- Header -->
    <div class="page-header anim-slide d2">
      <div>
        <div class="page-title">📖 Catalogue des livres</div>
        <div class="page-sub">Gérez l'ensemble des ouvrages de la bibliothèque DIT</div>
      </div>
      <div class="page-actions">
        <div class="search-wrap">
          <span class="search-icon">🔍</span>
          <input class="search-input" v-model="search" placeholder="Titre, auteur, ISBN..." @input="onSearch" />
        </div>
        <button class="btn btn-primary" @click="openModal()">
          <span>＋</span> Ajouter un livre
        </button>
      </div>
    </div>

    <!-- Table -->
    <div class="anim-slide d3">
      <div v-if="loading" class="loading-state">
        <div class="spinner"></div>
        <span class="loading-text">Chargement du catalogue...</span>
      </div>

      <div v-else-if="livres.length === 0" class="empty-state">
        <div class="empty-icon">📚</div>
        <div class="empty-title">Aucun livre trouvé</div>
        <div class="empty-desc">{{ search ? 'Aucun résultat pour "' + search + '"' : 'Commencez par ajouter votre premier livre.' }}</div>
        <button v-if="!search" class="btn btn-primary" style="margin-top:0.8rem" @click="openModal()">＋ Ajouter un livre</button>
      </div>

      <div v-else class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Titre</th>
              <th>Auteur</th>
              <th>ISBN</th>
              <th>Genre</th>
              <th>Année</th>
              <th>Statut</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="livre in livres" :key="livre.id">
              <td><span class="row-id">#{{ livre.id }}</span></td>
              <td>
                <div class="livre-title">{{ livre.titre }}</div>
                <div v-if="livre.editeur" class="livre-sub">{{ livre.editeur }}</div>
              </td>
              <td><span class="author-chip">{{ livre.auteur }}</span></td>
              <td><code class="isbn-code">{{ livre.isbn }}</code></td>
              <td>
                <span v-if="livre.genre" class="badge badge-navy">{{ livre.genre }}</span>
                <span v-else class="text-muted">—</span>
              </td>
              <td>{{ livre.annee || '—' }}</td>
              <td>
                <span :class="livre.disponible ? 'badge badge-success' : 'badge badge-danger'">
                  <span>{{ livre.disponible ? '●' : '●' }}</span>
                  {{ livre.disponible ? 'Disponible' : 'Emprunté' }}
                </span>
              </td>
              <td>
                <div class="action-btns">
                  <button class="btn btn-ghost btn-sm" @click="openModal(livre)" data-tip="Modifier">✏️</button>
                  <button class="btn btn-danger btn-sm" @click="supprimer(livre)" data-tip="Supprimer">🗑️</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
        <div class="table-footer">
          {{ livres.length }} livre{{ livres.length > 1 ? 's' : '' }} affiché{{ livres.length > 1 ? 's' : '' }}
        </div>
      </div>
    </div>

    <!-- Modal -->
    <div class="modal-backdrop" v-if="showModal" @click.self="showModal = false">
      <div class="modal-box">
        <div class="modal-head">
          <div class="modal-head-title">
            {{ editing ? '✏️ Modifier le livre' : '➕ Ajouter un livre' }}
          </div>
          <button class="modal-close" @click="showModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div v-if="erreur" class="alert alert-danger">⚠️ {{ erreur }}</div>
          <div class="form-grid">
            <div class="form-group" style="grid-column:1/-1">
              <label class="form-label">Titre *</label>
              <input class="form-control" v-model="form.titre" placeholder="Titre complet du livre" />
            </div>
            <div class="form-group">
              <label class="form-label">Auteur *</label>
              <input class="form-control" v-model="form.auteur" placeholder="Nom de l'auteur" />
            </div>
            <div class="form-group">
              <label class="form-label">ISBN *</label>
              <input class="form-control" v-model="form.isbn" placeholder="978-2-..." />
            </div>
            <div class="form-group">
              <label class="form-label">Éditeur</label>
              <input class="form-control" v-model="form.editeur" placeholder="Maison d'édition" />
            </div>
            <div class="form-group">
              <label class="form-label">Année</label>
              <input class="form-control" v-model.number="form.annee" type="number" placeholder="2024" min="1900" max="2030" />
            </div>
            <div class="form-group" style="grid-column:1/-1">
              <label class="form-label">Genre / Catégorie</label>
              <input class="form-control" v-model="form.genre" placeholder="Roman, Informatique, Sciences..." />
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
import { livresApi } from '../services/api'

const livres    = ref([])
const loading   = ref(true)
const showModal = ref(false)
const editing   = ref(null)
const saving    = ref(false)
const erreur    = ref('')
const search    = ref('')

const statStrip = computed(() => [
  { icon:'📚', label:'Total',        val: livres.value.length,                            color:'#3b82f6' },
  { icon:'✅', label:'Disponibles',  val: livres.value.filter(l => l.disponible).length,  color:'#10b981' },
  { icon:'🔄', label:'Empruntés',    val: livres.value.filter(l => !l.disponible).length, color:'#f59e0b' },
])

const emptyForm = () => ({ titre:'', auteur:'', isbn:'', editeur:'', annee: null, genre:'', disponible: true })
const form = ref(emptyForm())

let timer = null
function onSearch() {
  clearTimeout(timer)
  timer = setTimeout(fetchLivres, 280)
}

async function fetchLivres() {
  loading.value = true
  try {
    const res = search.value.trim() ? await livresApi.rechercher(search.value) : await livresApi.lister()
    livres.value = res.data
  } catch { livres.value = [] }
  finally { loading.value = false }
}

function openModal(livre = null) {
  editing.value = livre; erreur.value = ''
  form.value = livre ? { ...livre } : emptyForm()
  showModal.value = true
}

async function sauvegarder() {
  if (!form.value.titre || !form.value.auteur || !form.value.isbn) {
    erreur.value = 'Titre, auteur et ISBN sont obligatoires.'; return
  }
  saving.value = true; erreur.value = ''
  try {
    editing.value ? await livresApi.modifier(editing.value.id, form.value) : await livresApi.ajouter(form.value)
    showModal.value = false; await fetchLivres()
  } catch (e) { erreur.value = e.response?.data?.detail || 'Une erreur est survenue.' }
  finally { saving.value = false }
}

async function supprimer(livre) {
  if (!confirm(`Supprimer "${livre.titre}" ? Cette action est irréversible.`)) return
  try { await livresApi.supprimer(livre.id); await fetchLivres() }
  catch (e) { alert(e.response?.data?.detail || 'Impossible de supprimer.') }
}

onMounted(fetchLivres)
</script>

<style scoped>
.stats-strip{display:flex;gap:1rem;margin-bottom:1.4rem}
.ss-item{flex:1;background:var(--c-surface);border-radius:12px;border:1px solid var(--c-border);padding:1rem 1.3rem;display:flex;align-items:center;gap:0.8rem;box-shadow:var(--shadow);border-top:3px solid var(--ss-c);transition:transform 0.2s}
.ss-item:hover{transform:translateY(-2px)}
.ss-icon{font-size:1.4rem}
.ss-val{font-size:1.8rem;font-weight:900;color:var(--c-navy);letter-spacing:-0.03em}
.ss-label{font-size:0.75rem;color:var(--c-muted);font-weight:500}
.row-id{font-size:0.75rem;color:var(--c-muted);font-weight:600}
.livre-title{font-weight:600;color:var(--c-navy);font-size:0.875rem}
.livre-sub{font-size:0.72rem;color:var(--c-muted);margin-top:1px}
.author-chip{background:var(--c-bg);color:var(--c-text-2);padding:0.18rem 0.6rem;border-radius:99px;font-size:0.8rem;font-weight:500;border:1px solid var(--c-border)}
.isbn-code{font-family:monospace;font-size:0.78rem;background:var(--c-bg);padding:0.15rem 0.5rem;border-radius:5px;color:var(--c-navy-mid)}
.text-muted{color:var(--c-muted-2);font-size:0.8rem}
.action-btns{display:flex;gap:0.35rem}
.table-footer{padding:0.75rem 1.2rem;font-size:0.75rem;color:var(--c-muted);border-top:1px solid var(--c-border-2);text-align:right}
</style>
