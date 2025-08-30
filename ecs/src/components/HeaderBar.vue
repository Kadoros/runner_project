<template>
  <div class="header-bar">
  <header class="header">
    <div class="header-left">
      <h1><span class="header-title" @click="goHome">Track and Field</span></h1>
      <div class="season-end-date">
        <span 
          v-if="!seasonEndDate" 
          class="date-pending"
          :class="{ 'clickable': userRole === 'coach' }"
          @click="handleDateClick"
        >
          Season deadline pending
        </span>
        <span 
          v-else 
          class="date-display"
          :class="{ 'clickable': userRole === 'coach' }"
          @click="handleDateClick"
        >
          Season ends: {{ formatDate(seasonEndDate) }}
        </span>
        <input 
          v-show="showDatePicker && userRole === 'coach'"
          ref="dateInput"
          type="date"
          v-model="tempDate"
          :min="minDate"
          :max="maxDate"
          @change="showConfirmDialog"
          @keydown.escape="hideDatePicker"
          @click="openDatePicker"
          class="date-picker"
        />
      </div>
    </div>
    <div class="nav-search">
        <nav>
          <router-link to="/studentinfo">Student Information</router-link> |
          <router-link to="/events">Events</router-link> |
          <router-link to="/records">Records</router-link> |
          <router-link to="/ranking">Ranking</router-link>
        </nav>
        <button @click="logout" class="logout-btn">Logout</button>
      </div>
  </header>
  </div>
  
  <!-- Confirmation dialog - moved to body level -->
  <div v-if="showConfirm" class="confirm-dialog" @keydown.escape="cancelUpdate">
    <div class="confirm-content" @click.stop>
      <p>Set the deadline to {{ formatDate(tempDate) }}?</p>
      <div class="confirm-buttons">
        <button @click="confirmUpdate" class="btn-yes">Yes</button>
        <button @click="cancelUpdate" class="btn-no">No</button>
      </div>
    </div>
  </div>
  
  <!-- Message popup - moved to body level -->
  <MessagePopup 
    :visible="showMessagePopup"
    :message="popupMessage"
    @close="closeMessagePopup"
  />
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ref, nextTick, computed, onMounted, onUnmounted } from 'vue'
import api from '../utils/axios.js'
import MessagePopup from './MessagePopup.vue'

// Props definition
defineProps({
  title: {
    type: String,
    default: 'Track and Field'
  }
})

const router = useRouter()

// User role (from localStorage)
const userRole = ref(localStorage.getItem('role') || '')

// Season end date management
const seasonEndDate = ref(null) // Date not set initially
const showDatePicker = ref(false)
const tempDate = ref('')
const dateInput = ref(null)
const showConfirm = ref(false)

// Message popup management
const showMessagePopup = ref(false)
const popupMessage = ref('')

// Load initial deadline from backend
onMounted(async () => {
  await loadDeadline()
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})

// Load deadline from backend
async function loadDeadline() {
  try {
    const response = await api.get('/get_deadline')
    
    if (response.data && response.data.deadline) {
      seasonEndDate.value = response.data.deadline
    }
  } catch (error) {
    console.error('Error loading deadline:', error)
    // Continue with null deadline if API fails
  }
}

// Date range settings (semester basis: June 1st ~ December 31st or January 1st ~ May 31st)
const minDate = computed(() => {
  const today = new Date()
  const currentMonth = today.getMonth() + 1 // 1-12
  const currentYear = today.getFullYear()
  
  if (currentMonth >= 6) {
    // Fall semester (June-December): later date between today and June 1st
    const semesterStart = new Date(currentYear, 5, 1) // June 1st
    return today > semesterStart ? today.toISOString().split('T')[0] : `${currentYear}-06-01`
  } else {
    // Spring semester (January-May): later date between today and January 1st
    const semesterStart = new Date(currentYear, 0, 1) // January 1st
    return today > semesterStart ? today.toISOString().split('T')[0] : `${currentYear}-01-01`
  }
})

const maxDate = computed(() => {
  const today = new Date()
  const currentMonth = today.getMonth() + 1 // 1-12
  const currentYear = today.getFullYear()
  
  if (currentMonth >= 6) {
    // Fall semester (June-December): until December 31st
    return `${currentYear}-12-31`
  } else {
    // Spring semester (January-May): until May 31st
    return `${currentYear}-05-31`
  }
})

function goHome() {
  router.push('/home')
}

function logout() {
  // localStorage에서 사용자 정보 제거
  localStorage.removeItem('role')
  localStorage.removeItem('user_id')
  localStorage.removeItem('username')
  localStorage.removeItem('winners')
  localStorage.removeItem('access_token')
  localStorage.removeItem('staySignedIn') // staySignedIn 설정도 제거
  
  // 사용자에게 로그아웃 메시지 표시
  showMessage('Successfully logged out')
  
  // 잠시 후 로그인 페이지로 리다이렉트
  setTimeout(() => {
    router.push('/')
  }, 1500)
}

function handleDateClick() {
  if (userRole.value === 'coach') {
    showDatePicker.value = true
    tempDate.value = seasonEndDate.value || ''
    
    // Use nextTick to execute after DOM update
    nextTick(() => {
      if (dateInput.value) {
        openDatePicker()
      } else {
        console.warn('dateInput ref is null')
        // Try again
        setTimeout(() => {
          if (dateInput.value) {
            openDatePicker()
          }
        }, 50)
      }
    })
  }
}

function openDatePicker() {
  if (dateInput.value) {
    try {
      dateInput.value.showPicker() // Show calendar immediately
    } catch (error) {
      // For browsers that don't support showPicker
    }
    dateInput.value.focus()
  } else {
    console.warn('dateInput.value is null in openDatePicker')
  }
}

function showConfirmDialog() {
  if (tempDate.value) {
    const selectedDate = new Date(tempDate.value)
    const today = new Date()
    const currentMonth = today.getMonth() + 1
    const currentYear = today.getFullYear()
    
    let minAllowedDate, maxAllowedDate
    
    if (currentMonth >= 6) {
      // Fall semester: June 1st ~ December 31st
      minAllowedDate = new Date(currentYear, 5, 1) // June 1st
      maxAllowedDate = new Date(currentYear, 11, 31) // December 31st
    } else {
      // Spring semester: January 1st ~ May 31st
      minAllowedDate = new Date(currentYear, 0, 1) // January 1st
      maxAllowedDate = new Date(currentYear, 4, 31) // May 31st
    }
    
    // Must be after current date
    const actualMinDate = today > minAllowedDate ? today : minAllowedDate
    
    // Date validation
    if (selectedDate >= actualMinDate && selectedDate <= maxAllowedDate) {
      showConfirm.value = true
      showDatePicker.value = false
    } else {
      const periodName = currentMonth >= 6 ? 'Fall semester (June~December)' : 'Spring semester (January~May)'
      showMessage(`Please set the season deadline within the ${periodName} period after today.`)
      tempDate.value = seasonEndDate.value || ''
      showDatePicker.value = false
    }
  }
}

// Outside click detection function
function handleClickOutside(event) {
  if (showDatePicker.value && dateInput.value) {
    // If clicked element is not date input or its parent element
    const seasonEndDateElement = dateInput.value.closest('.season-end-date')
    if (seasonEndDateElement && !seasonEndDateElement.contains(event.target)) {
      // Close only when confirm dialog is not open
      if (!showConfirm.value) {
        hideDatePicker()
      }
    }
  }
}

onMounted(async () => {
  await loadDeadline()
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})

async function confirmUpdate() {
  console.log('confirmUpdate called with tempDate:', tempDate.value)
  try {
    const response = await api.put('/set_deadline', {
      deadline: tempDate.value
    })
    
    if (response.data && response.data.deadline) {
      seasonEndDate.value = response.data.deadline
      showMessage('Season deadline has been successfully updated.')
    } else {
      showMessage('Failed to update season deadline.')
    }
  } catch (error) {
    console.error('Error updating deadline:', error)
    showMessage('An error occurred while updating season deadline.')
  } finally {
    showConfirm.value = false
    tempDate.value = ''
  }
}

function cancelUpdate() {
  showConfirm.value = false
  tempDate.value = seasonEndDate.value || ''
}

function hideDatePicker() {
  showDatePicker.value = false
  showConfirm.value = false
}

function showMessage(message) {
  popupMessage.value = message
  showMessagePopup.value = true
}

function closeMessagePopup() {
  showMessagePopup.value = false
  popupMessage.value = ''
}

function formatDate(dateString) {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

</script>

<style scoped>

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 2rem;
  background-color: #5c40b1;
  flex-wrap: wrap;
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.header h1 {
  font-size: 2rem;
  color: white;
  margin: 0;
}

.season-end-date {
  position: relative;
  font-size: 0.9rem;
  color: #e0e0e0;
}

.date-pending {
  font-style: italic;
  opacity: 0.8;
}

.date-pending.clickable {
  cursor: pointer;
  padding: 2px 4px;
  border-radius: 3px;
  transition: background-color 0.2s;
}

.date-pending.clickable:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.date-display {
  font-weight: 500;
}

.date-display.clickable {
  cursor: pointer;
  padding: 2px 4px;
  border-radius: 3px;
  transition: background-color 0.2s;
}

.date-display.clickable:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.date-picker {
  position: absolute;
  top: 100%;
  left: 0;
  margin-top: 4px;
  padding: 8px 12px;
  border: 2px solid #5c40b1;
  border-radius: 4px;
  background-color: white;
  color: #333;
  font-size: 0.9rem;
  z-index: 1000;
  min-width: 160px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.confirm-dialog {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 9999;
}

.confirm-content {
  background-color: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  text-align: center;
  min-width: 300px;
}

.confirm-content p {
  margin-bottom: 1.5rem;
  font-size: 1.1rem;
  color: #333;
}

.confirm-buttons {
  display: flex;
  gap: 1rem;
  justify-content: center;
}

.btn-yes, .btn-no {
  padding: 0.5rem 1.5rem;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-yes {
  background-color: #5c40b1;
  color: white;
}

.btn-yes:hover {
  background-color: #4a339a;
}

.btn-no {
  background-color: #ccc;
  color: #333;
}

.btn-no:hover {
  background-color: #bbb;
}

.nav-search {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

nav {
  display: flex;
  gap: 1rem;
}

nav a {
  color: white;
  text-decoration: none;
  font-weight: bold;
}

nav a:hover {
  text-decoration: underline;
}

.logout-btn {
  background-color: #e74c3c;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  font-size: 0.9rem;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.2s;
}

.logout-btn:hover {
  background-color: #c0392b;
}

.header-title {
  cursor: pointer;
}
</style>
