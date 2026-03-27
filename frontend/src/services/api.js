import axios from 'axios'

const LIVRES_URL     = '/api-livres'
const UTILISATEURS_URL = '/api-utilisateurs'
const EMPRUNTS_URL   = '/api-emprunts'

// ── Livres ──────────────────────────────────────────────────────────────────
export const livresApi = {
  lister:     ()       => axios.get(`${LIVRES_URL}/livres`),
  rechercher: (q)      => axios.get(`${LIVRES_URL}/livres/recherche`, { params: { q } }),
  obtenir:    (id)     => axios.get(`${LIVRES_URL}/livres/${id}`),
  ajouter:    (data)   => axios.post(`${LIVRES_URL}/livres`, data),
  modifier:   (id, d)  => axios.put(`${LIVRES_URL}/livres/${id}`, d),
  supprimer:  (id)     => axios.delete(`${LIVRES_URL}/livres/${id}`),
}

// ── Utilisateurs ─────────────────────────────────────────────────────────────
export const utilisateursApi = {
  lister:      ()       => axios.get(`${UTILISATEURS_URL}/utilisateurs`),
  parType:     (type)   => axios.get(`${UTILISATEURS_URL}/utilisateurs/type/${type}`),
  obtenir:     (id)     => axios.get(`${UTILISATEURS_URL}/utilisateurs/${id}`),
  inscrire:    (data)   => axios.post(`${UTILISATEURS_URL}/utilisateurs`, data),
  modifier:    (id, d)  => axios.put(`${UTILISATEURS_URL}/utilisateurs/${id}`, d),
  supprimer:   (id)     => axios.delete(`${UTILISATEURS_URL}/utilisateurs/${id}`),
}

// ── Emprunts ─────────────────────────────────────────────────────────────────
export const empruntsApi = {
  historique:  ()   => axios.get(`${EMPRUNTS_URL}/emprunts`),
  enCours:     ()   => axios.get(`${EMPRUNTS_URL}/emprunts/en-cours`),
  retards:     ()   => axios.get(`${EMPRUNTS_URL}/emprunts/retards`),
  emprunter:   (d)  => axios.post(`${EMPRUNTS_URL}/emprunts`, d),
  retourner:   (id) => axios.put(`${EMPRUNTS_URL}/emprunts/${id}/retour`),
}
