<template>
  <div class="home">
    <header class="header">
      <HeaderBar/>
    </header>

    <main class="main-content">
      <aside class="awards-sidebar">
        <div class="sidebar-title">Special Awards</div>
        <ul class="awards-list">
          <li v-if="awards.mvp" class="award-item">
            <span class="award-icon mvp">🏆</span>
            <span>
              <strong>MVP</strong><br />
              <span class="award-name">{{ awards.mvp.name }}</span>
            </span>
          </li>
          <li v-if="awards.mostImproved" class="award-item">
            <span class="award-icon improved">📈</span>
            <span>
              <strong>Most Improved</strong><br />
              <span class="award-name">{{ awards.mostImproved.name }}</span>
            </span>
          </li>
          <li v-if="awards.coachAward" class="award-item">
            <span class="award-icon coach">⭐</span>
            <span>
              <strong>Coach Award</strong><br />
              <span class="award-name">{{ awards.coachAward.name }}</span>
            </span>
            <button v-if="userRole === 'coach'" class="set-btn" @click="openCoachAwardPopup">Set</button>
          </li>
          <li v-if="!awards.coachAward && userRole === 'coach'" class="award-item">
            <span class="award-icon coach">⭐</span>
            <span>
              <strong>Coach Award</strong><br />
              <span class="award-name">Not assigned</span>
            </span>
            <button class="set-btn" @click="openCoachAwardPopup">Set</button>
          </li>
          <!-- Fallback when no awards data -->
          <li v-if="!awards.mvp && !awards.mostImproved && !awards.coachAward" class="award-item">
            <span class="award-icon">🏆</span>
            <span>No awards data available</span>
          </li>
        </ul>
      </aside>
      
      <aside class="sidebar">
        <div class="sidebar-title">Top Best Runners of the Month</div>
        <ul class="runner-list">
          <li v-for="(winner, contentType) in winners" :key="contentType">
            <span class="medal gold">🥇</span>
            <span>{{ winner.name }}<br /><small>{{ contentType }}</small></span>
          </li>
          <!-- Fallback when no winners data -->
          <li v-if="!winners || Object.keys(winners).length === 0">
            <span class="medal gold">🥇</span>
            <span>No data available<br /><small>-</small></span>
          </li>
        </ul>
      </aside>
      <section class="card-grid">
        <div class="card" @click="goTo('studentinfo')">
          <div class="icon user"></div>
          <div class="card-title">Student<br />Information</div>
        </div>
        <div class="card" @click="goTo('events')">
          <div class="icon calendar"></div>
          <div class="card-title">Events</div>
        </div>
        <div class="card" @click="goTo('records')">
          <div class="icon medal"></div>
          <div class="card-title">Records</div>
        </div>
        <div class="card" @click="goTo('ranking')">
          <div class="icon ranking"></div>
          <div class="card-title">Ranking</div>
        </div>
      </section>
    </main>
    
    <!-- Coach Award Selection Popup -->
    <div v-if="showCoachAwardPopup" class="popup-overlay" @click="closeCoachAwardPopup">
      <div class="popup-content" @click.stop>
        <h3>Set Coach Award</h3>
        <div class="student-search">
          <input 
            type="text" 
            v-model="studentSearch" 
            placeholder="Search for student..." 
            class="search-input"
            @input="filterStudents"
          />
          <div v-if="filteredStudents.length > 0" class="student-dropdown">
            <div 
              v-for="student in filteredStudents" 
              :key="student.user_id"
              class="student-option"
              @click="selectStudent(student)"
            >
              {{ student.first_name }} {{ student.sur_name }} ({{ student.user_id }})
            </div>
          </div>
        </div>
        <div v-if="selectedStudent" class="selected-student">
          <strong>Selected:</strong> {{ selectedStudent.first_name }} {{ selectedStudent.sur_name }}
        </div>
        <div class="popup-buttons">
          <button class="confirm-btn" @click="setCoachAward" :disabled="!selectedStudent">Set Award</button>
          <button class="cancel-btn" @click="closeCoachAwardPopup">Cancel</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ref, onMounted } from 'vue'
import HeaderBar from '../components/HeaderBar.vue'
import api from '../utils/axios.js'

const router = useRouter()
const winners = ref({})
const awards = ref({
  mvp: null,
  mostImproved: null,
  coachAward: null
})
const userRole = ref(localStorage.getItem('role') || '')

// Coach Award Popup variables
const showCoachAwardPopup = ref(false)
const students = ref([])
const studentSearch = ref('')
const filteredStudents = ref([])
const selectedStudent = ref(null)

// Load winners data from localStorage
onMounted(async () => {
  try {
    const winnersData = localStorage.getItem('winners')
    if (winnersData) {
      winners.value = JSON.parse(winnersData)
    }
  } catch (error) {
    console.error('Error loading winners data:', error)
  }
  
  // Load awards data from API
  await loadAwards()
})

// Load special awards from backend
async function loadAwards() {
  try {
    const response = await api.get('/awards')
    
    if (response.data) {
      awards.value = {
        mvp: response.data.mvp || null,
        mostImproved: response.data.most_improved || null,
        coachAward: response.data.coach_award || null
      }
    }
  } catch (error) {
    console.error('Error loading awards:', error)
    // Continue with empty awards if API fails
  }
}

function goTo(page) {
  router.push(`/${page}`)
}

// Load students data for coach award selection
async function loadStudents() {
  try {
    const response = await api.get('/students')
    students.value = response.data || []
  } catch (error) {
    console.error('Error loading students:', error)
    students.value = []
  }
}

// Open coach award popup
function openCoachAwardPopup() {
  showCoachAwardPopup.value = true
  studentSearch.value = ''
  filteredStudents.value = []
  selectedStudent.value = null
  loadStudents()
}

// Close coach award popup
function closeCoachAwardPopup() {
  showCoachAwardPopup.value = false
  studentSearch.value = ''
  filteredStudents.value = []
  selectedStudent.value = null
}

// Filter students based on search input
function filterStudents() {
  if (studentSearch.value.length < 1) {
    filteredStudents.value = []
    return
  }
  
  const searchTerm = studentSearch.value.toLowerCase()
  filteredStudents.value = students.value.filter(student => 
    student.first_name.toLowerCase().includes(searchTerm) ||
    student.sur_name.toLowerCase().includes(searchTerm) ||
    student.user_id.toString().includes(searchTerm)
  ).slice(0, 10) // Limit to 10 results
}

// Select a student from dropdown
function selectStudent(student) {
  selectedStudent.value = student
  studentSearch.value = `${student.first_name} ${student.sur_name}`
  filteredStudents.value = []
}

// Set coach award via API
async function setCoachAward() {
  if (!selectedStudent.value) return
  
  try {
    const response = await api.post('/awards/coach', {
      student_id: selectedStudent.value.user_id
    })
    
    if (response.status === 200) {
      // Update the awards data
      awards.value.coachAward = {
        name: `${selectedStudent.value.first_name} ${selectedStudent.value.sur_name}`,
        student_id: selectedStudent.value.user_id
      }
      closeCoachAwardPopup()
      // Optionally show success message
    }
  } catch (error) {
    console.error('Error setting coach award:', error)
    alert('Failed to set coach award. Please try again.')
  }
}

</script>

<style scoped>
.home {
  font-family: 'Segoe UI', sans-serif;
  background: #f5f3fa;
  min-height: 100vh;
}

.main-content {
  display: flex;
  justify-content: center;
  align-items: flex-start;
  gap: 2rem;
  padding: 2.5rem 0;
  max-width: 1200px;
  margin: 0 auto;
}

.awards-sidebar {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(95, 75, 139, 0.08);
  padding: 1.5rem 1.2rem;
  min-width: 250px;
  max-width: 260px;
  color: #5f4b8b;
  font-weight: bold;
  margin-top: 0.5rem;
}

.awards-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.award-item {
  display: flex;
  align-items: center;
  margin-bottom: 1.2rem;
  font-size: 0.95rem;
  gap: 0.8rem;
  position: relative;
}

.set-btn {
  position: absolute;
  right: 0;
  background: #5c40b1;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 0.3rem 0.6rem;
  font-size: 0.8rem;
  cursor: pointer;
  transition: background 0.2s;
}

.set-btn:hover {
  background: #4a3391;
}

.award-icon {
  font-size: 1.8rem;
  width: 2.5rem;
  display: inline-block;
  text-align: center;
}

.award-icon.mvp {
  filter: drop-shadow(0 0 3px rgba(255, 215, 0, 0.6));
}

.award-icon.improved {
  filter: drop-shadow(0 0 3px rgba(34, 139, 34, 0.6));
}

.award-icon.coach {
  filter: drop-shadow(0 0 3px rgba(255, 165, 0, 0.6));
}

.award-name {
  color: #4a3391;
  font-size: 0.9rem;
}

.sidebar {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(95, 75, 139, 0.08);
  padding: 1.5rem 1.2rem;
  min-width: 200px;
  max-width: 210px;
  color: #5f4b8b;
  font-weight: bold;
  margin-top: 0.5rem;
}

.sidebar-title {
  font-size: 1.1rem;
  text-align: left;
  margin-bottom: 1.2rem;
  text-decoration: underline;
  font-weight: bold;
}

.runner-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.runner-list li {
  display: flex;
  align-items: center;
  margin-bottom: 1.1rem;
  font-size: 1rem;
  gap: 0.7rem;
}

.medal {
  font-size: 1.5rem;
  width: 2.2rem;
  display: inline-block;
  text-align: center;
}

.card-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
  gap: 2rem;
  min-width: 380px;
  min-height: 400px;
  flex-shrink: 0;
}

.card {
  background: #e6e2f5;
  border-radius: 18px;
  box-shadow: 0 4px 12px rgba(95, 75, 139, 0.10);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: transform 0.15s, box-shadow 0.15s;
  padding: 2.2rem 1.2rem;
  min-width: 180px;
  min-height: 150px;
  text-align: center;
}

.card:hover {
  transform: translateY(-6px) scale(1.03);
  box-shadow: 0 8px 24px rgba(95, 75, 139, 0.18);
}

.card-title {
  font-size: 1.45rem;
  font-weight: bold;
  color: #5f4b8b;
  margin-top: 1.1rem;
  line-height: 1.2;
  text-shadow: 0 1px 0 #fff;
}

.icon {
  width: 54px;
  height: 54px;
  margin: 0 auto;
  background-size: contain;
  background-repeat: no-repeat;
  background-position: center;
}
.icon.user {
  background-image: url('data:image/svg+xml;utf8,<svg fill="rgb(95,75,139)" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><circle cx="24" cy="16" r="10"/><ellipse cx="24" cy="38" rx="16" ry="8"/></svg>');
}
.icon.calendar {
  background-image: url('data:image/svg+xml;utf8,<svg fill="rgb(95,75,139)" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect x="8" y="12" width="32" height="28" rx="4"/><rect x="8" y="8" width="32" height="8" rx="2"/><rect x="14" y="20" width="6" height="6"/><rect x="24" y="20" width="6" height="6"/><rect x="34" y="20" width="6" height="6"/></svg>');
}
.icon.medal {
  background-image: url('data:image/svg+xml;utf8,<svg fill="rgb(95,75,139)" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><circle cx="24" cy="20" r="10"/><rect x="18" y="30" width="12" height="10" rx="2"/><rect x="14" y="40" width="20" height="4" rx="2"/></svg>');
}
.icon.ranking {
  background-image: url('data:image/svg+xml;utf8,<svg fill="rgb(95,75,139)" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="none" stroke="rgb(95,75,139)" stroke-width="4"/><path d="M24 12v12l8 8" stroke="rgb(95,75,139)" stroke-width="4" fill="none"/></svg>');
}

/* Coach Award Popup Styles */
.popup-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.popup-content {
  background: white;
  border-radius: 16px;
  padding: 2rem;
  min-width: 400px;
  max-width: 500px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
}

.popup-content h3 {
  margin: 0 0 1.5rem 0;
  color: #5c40b1;
  text-align: center;
}

.student-search {
  position: relative;
  margin-bottom: 1rem;
}

.search-input {
  width: 100%;
  padding: 0.8rem;
  border: 2px solid #e0d6f7;
  border-radius: 8px;
  font-size: 1rem;
  outline: none;
  box-sizing: border-box;
}

.search-input:focus {
  border-color: #5c40b1;
}

.student-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: white;
  border: 2px solid #e0d6f7;
  border-top: none;
  border-radius: 0 0 8px 8px;
  max-height: 200px;
  overflow-y: auto;
  z-index: 1001;
}

.student-option {
  padding: 0.8rem;
  cursor: pointer;
  border-bottom: 1px solid #f0f0f0;
  transition: background 0.2s;
}

.student-option:hover {
  background: #f5f3fa;
}

.student-option:last-child {
  border-bottom: none;
}

.selected-student {
  margin: 1rem 0;
  padding: 0.8rem;
  background: #e6e1f0;
  border-radius: 8px;
  color: #5c40b1;
}

.popup-buttons {
  display: flex;
  gap: 1rem;
  justify-content: center;
  margin-top: 1.5rem;
}

.confirm-btn, .cancel-btn {
  padding: 0.8rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: background 0.2s;
}

.confirm-btn {
  background: #5c40b1;
  color: white;
}

.confirm-btn:hover:not(:disabled) {
  background: #4a3391;
}

.confirm-btn:disabled {
  background: #b3a1e6;
  cursor: not-allowed;
}

.cancel-btn {
  background: #e0d6f7;
  color: #5c40b1;
}

.cancel-btn:hover {
  background: #d0c4f0;
}
</style>
