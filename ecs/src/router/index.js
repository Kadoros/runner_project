import { createRouter, createWebHistory } from 'vue-router'
import Login from '@/views/Login.vue'
import SignUp from '@/views/SignUp.vue'
import Home from '@/views/Home.vue'
import StudentInfo from '@/views/StudentInfo.vue'
import Events from '@/views/Events.vue'
import Records from '@/views/Records.vue'
import Ranking from '@/views/Ranking.vue'
import Find from '@/views/Find.vue'

const routes = [
  { path: '/', name: 'Login', component: Login },
  { path: '/signup', name: 'SignUp', component: SignUp },
  { path: '/home', name: 'Home', component: Home, meta: { requiresAuth: true } },
  { path: '/studentinfo', name: 'StudentInfo', component: StudentInfo, meta: { requiresAuth: true } },
  { path: '/events', name: 'Events', component: Events, meta: { requiresAuth: true } },
  { path: '/records', name: 'Results', component: Records, meta: { requiresAuth: true } },
  { path: '/ranking', name: 'Ranking', component: Ranking, meta: { requiresAuth: true } },
  { path: '/find', name: 'Find', component: Find }
]

const router = createRouter({
  history: createWebHistory(),
  routes
});

// Navigation guard to check authentication
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  const role = localStorage.getItem('role')
  const staySignedIn = localStorage.getItem('staySignedIn') === 'true'
  
  // If route requires authentication
  if (to.meta.requiresAuth) {
    if (token && role) {
      next() // User is authenticated, proceed
    } else {
      next('/') // Redirect to login
    }
  } 
  // If user is authenticated and trying to access login page
  else if (to.name === 'Login' && token && role && staySignedIn) {
    next('/home') // Redirect to home instead
  } 
  else {
    next() // Proceed normally
  }
})

export {router}