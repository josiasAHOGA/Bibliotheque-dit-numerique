import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/',             name: 'Dashboard',    component: () => import('../views/DashboardView.vue') },
  { path: '/livres',       name: 'Livres',       component: () => import('../views/LivresView.vue') },
  { path: '/utilisateurs', name: 'Utilisateurs', component: () => import('../views/UtilisateursView.vue') },
  { path: '/emprunts',     name: 'Emprunts',     component: () => import('../views/EmpruntsView.vue') },
  { path: '/retards',      name: 'Retards',      component: () => import('../views/RetardsView.vue') },
]

export default createRouter({ history: createWebHistory(), routes })
