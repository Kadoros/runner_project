import { createApp } from 'vue'
import App from './App.vue'

// Import the created Vue router
import { router } from './router/index.js'

const app = createApp(App)
app.use(router)  // Use router
app.mount('#app')