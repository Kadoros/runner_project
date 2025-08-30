<template>
  <div class="login-container">
    <div class="logo-section">
      <img src="@/assets/bears-logo.png" alt="Bears Logo" class="logo" />
      <div class="coach-text">Track and Field Coach Sign In</div>
    </div>

    <div class="form-section">
      <h2>ID / Phone Number</h2>
      <input type="text" placeholder="ID" v-model="id" />
      <input type="password" placeholder="Password" v-model="password" />
      <div class="stay-signed-in">
        <input type="checkbox" id="staySignedIn" v-model="staySignedIn" />
        <label for="staySignedIn">Stay Signed In</label>
      </div>
      <button @click="signIn">Sign In</button>
      <div class="links">
        Forgot your
        <a @click.prevent="goFind('PASSWORD')" style="cursor:pointer;">Password</a> or
        <a @click.prevent="goFind('ID')" style="cursor:pointer;">ID</a> |
        <router-link to="/signup">Sign Up</router-link>
      </div>
    </div>

    <MessagePopup
      :visible="showMessage"
      :message="messageContent"
      @close="showMessage = false"
      @confirm="afterPopupConfirm"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import MessagePopup from '../components/MessagePopup.vue'
import { useRouter } from 'vue-router'

// 상태 선언
const id = ref('')
const password = ref('')
const staySignedIn = ref(false)

const showMessage = ref(false)
const messageContent = ref('')

const router = useRouter()

// Check if user is already logged in when component mounts
onMounted(() => {
  const token = localStorage.getItem('access_token')
  const role = localStorage.getItem('role')
  const shouldStaySignedIn = localStorage.getItem('staySignedIn') === 'true'
  
  // If user has valid login and chose to stay signed in, redirect to home
  if (token && role && shouldStaySignedIn) {
    router.push('/home')
  }
})

function afterPopupConfirm (){
  showMessage.value = false
}

const goFind = (tab) => {
  router.push({ path: '/find', query: { tab } })
}

// 로그인 함수
const signIn = async () => {
  try {

    // 입력값 검증
    if (!id.value || !password.value) {
      messageContent.value = 'Please enter ID and password.'
      showMessage.value = true;
      return;
    }

    // 추후 FastAPI 백엔드 연동
    const response = await axios.post('http://localhost:8000/login', {
      user_id: id.value,
      password: password.value,
    })

    const token = response.data.access_token;

    localStorage.setItem('role', response.data.role)
    localStorage.setItem('access_token', token);
    
    // Store staySignedIn preference
    localStorage.setItem('staySignedIn', staySignedIn.value.toString());
    
    // Store winners information if available
    if (response.data.winners) {
      localStorage.setItem('winners', JSON.stringify(response.data.winners));
    }

    showMessage.value = true;
    router.push('/home') // Navigate to home page on successful login
  } catch (error) {
    showMessage.value = true;
    messageContent.value = 'ID or password does not match.'
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 60px;
  gap: 60px;
  font-family: 'Arial', sans-serif;
}

.logo-section {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.logo {
  width: 180px;
  height: 180px;
  object-fit: contain;
}

.coach-text {
  margin-top: 20px;
  background-color: #5f4b8b;
  color: white;
  padding: 10px 20px;
  border-radius: 8px;
  font-weight: bold;
  text-align: center;
}

.form-section {
  background: #f9f9f9;
  border-radius: 12px;
  padding: 30px 40px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.form-section h2 {
  margin-bottom: 20px;
}

input[type="text"],
input[type="password"] {
  width: 100%;
  padding: 12px;
  margin-bottom: 15px;
  border: none;
  border-radius: 8px;
  background-color: #e0dff0;
}

.stay-signed-in {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  font-size: 0.9em;
}

button {
  width: 100%;
  padding: 12px;
  background-color: #5f4b8b;
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: bold;
  cursor: pointer;
}

.links {
  margin-top: 15px;
  font-size: 0.85em;
  text-align: center;
}

.links a {
  color: #5f4b8b;
  text-decoration: none;
  margin: 0 4px;
}
</style>
