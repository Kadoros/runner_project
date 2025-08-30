<template>
  <div class="student-info">
    <main>
      <div class="table-wrapper">
        <div class="table-container">
          <h2 class="section-title">Student Information</h2>
          <div class="table-search">
            <input type="text" placeholder="Search..." v-model="search" />
          </div>
        </div>
        <table>
          <thead>
            <tr>
              <th>Score</th>
              <th>Student ID</th>
              <th>Firstname</th>
              <th>Surname</th>
              <th>Phone No.</th>
              <th>Gender</th>
              <th>Date of Birth</th>
              <th v-if="userRole === 'coach'"></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(student, idx) in pagedStudents" :key="student.id + student.date_of_birth">
              <!--score is center-aligned-->
              <td class="score">{{ student.score }}</td>
              <td>{{ student.user_id }}</td>
              <td>{{ student.first_name }}</td>
              <td>{{ student.sur_name }}</td>
              <td>{{ student.phone_number }}</td>
              <td>{{ student.gender }}</td>
              <td>{{ student.date_of_birth }}</td>
              <td v-if="userRole === 'coach'" style="position:relative;">
                <button class="menu-btn" @click="openMenu(idx)">⋮</button>
                <div v-if="menuOpenIndex === idx" class="menu-popup">
                  <button class="modify-btn" @click="modifyStudent(idx)">Modify</button>
                  <button class="delete-btn" @click="deleteStudent(idx)">Delete</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </main>

    <div class="pagination">
        <button
          v-for="page in totalPages"
          :key="page"
          :class="{ active: page === currentPage }"
          @click="setPage(page)"
        >
          {{ page }}
        </button>
      </div>

      <MessagePopup
        :visible="showMessage"
        :message="messageContent"
        @close="showMessage = false"
        @confirm="afterPopupConfirm"
      />

      <StudentInfoPopup
        v-if="showEditPopup"
        :student="selectedStudent"
        :isModal="true"
        @close="showEditPopup = false"
        @updated="handleStudentUpdated"
      />
  </div>
</template>

<script setup>

import { ref, computed, onMounted, nextTick } from 'vue'
import api from '../utils/axios.js'
import MessagePopup from '../components/MessagePopup.vue'
import StudentInfoPopup from '../components/StudentInfoPopup.vue'

const currentPage = ref(1)
const pageSize = 10

const messageContent = ref('')
const showMessage = ref(false)

const userRole = ref(localStorage.getItem('role') || '')
const menuOpenIndex = ref(null)
const menuPopupPosition = ref({ top: 0, left: 0 })

const showEditPopup = ref(false)
const selectedStudent = ref(null)

function modifyStudent(idx) {
  selectedStudent.value = { ...pagedStudents.value[idx] }
  showEditPopup.value = true
  closeMenu()
}

function handleStudentUpdated(updatedStudent) {
  // Update student information in the students array
  const idx = students.value.findIndex(s => s.user_id === updatedStudent.user_id)
  if (idx !== -1) students.value[idx] = { ...updatedStudent }
  showEditPopup.value = false
}

const search = ref('')

function openMenu(idx) {
  menuOpenIndex.value = idx
  nextTick(() => {
    // Calculate button position to set menu-popup position
    const btn = event.target.getBoundingClientRect()
    menuPopupPosition.value = {
      top: btn.bottom + window.scrollY + 4,
      left: btn.right + window.scrollX - 120 // Move left by menu width
    }
  })

  document.addEventListener('mousedown', handleClickOutside);
}
function closeMenu() {
  menuOpenIndex.value = null
  document.removeEventListener('mousedown', handleClickOutside);
}

function handleClickOutside(event) {
  const menuPopup = document.querySelector('.menu-popup')
  if (menuPopup && !menuPopup.contains(event.target)) {
    closeMenu()
  }
}

async function deleteStudent(idx) {
  try {
    // Find the actual students array index from pagedStudents
    const studentToDelete = pagedStudents.value[idx]
    const studentId = studentToDelete.user_id
    if (!studentId) {
      console.error('Student ID not found.')
      closeMenu()
      return
    }
    const res = await api.post(`/delete_user/${studentId}`)
    
    // Remove the student from students array
    const realIdx = students.value.findIndex(s => s.user_id === studentId)
    if (realIdx !== -1) {
      students.value.splice(realIdx, 1)
    }
  } catch (e) {
    console.error('Failed to delete student information:', e)
  }
  closeMenu()
}

function afterPopupConfirm() {
  showPopup.value = false
}

const pagedStudents = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredStudents.value.slice(start, start + pageSize)
})

const totalPages = computed(() =>
  Math.ceil(students.value.length / pageSize)
)

function setPage(page) {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
  }
}

const showPopup = ref(false)
const students = ref([]) // Initial empty array

async function fetchStudents() {
  try {
    const res = await api.get('/students') // Backend endpoint
    students.value = res.data
    console.log('Fetched students:', students.value)
  } catch (e) {
    // Error handling (e.g., alert('Failed to load student information'))
    students.value = []
  }
}

const filteredStudents = computed(() => {
  const keyword = search.value.toLowerCase()
  return students.value.filter(s => {
    return (
      String(s.score || '').toLowerCase().includes(keyword) ||
      String(s.user_id).toLowerCase().includes(keyword) ||
      String(s.first_name).toLowerCase().includes(keyword) ||
      String(s.sur_name).toLowerCase().includes(keyword) ||
      String(s.phone_number).toLowerCase().includes(keyword) ||
      String(s.gender).toLowerCase().includes(keyword) ||
      String(s.date_of_birth).toLowerCase().includes(keyword)
    )
  })
})

onMounted(fetchStudents)

</script>

<style scoped>
.student-info {
  font-family: 'Segoe UI', sans-serif;
  color: #333;
  background: white;
}

/* ✅ 핵심: 테이블을 적당한 폭으로 중앙 정렬 */
main {
  display: flex;
  justify-content: center;
  padding: 2rem 0;
}

.table-wrapper {
  overflow-x: auto;
  border-radius: 8px;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th, td {
  padding: 1rem;
  text-align: left;
}

.add-icon {
  background-color: #5c40b1;
  color: white;
  font-size: 1.2rem;
  border: none;
  border-radius: 50%;
  width: 36px;
  aspect-ratio: 1;
  cursor: pointer;
  display: inline-flex;
  justify-content: center;
  align-items: center;
}

.add-icon:hover {
  background-color: #4a3391;
}

.popup {
  position: fixed;
  top: 15%;
  left: 15%;
  right: 15%;
  background-color: #d8d0ec;
  padding: 2rem;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.3);
  z-index: 10;
}

.popup h2 {
  margin-bottom: 1rem;
}

.icon-wrapper {
  display: flex;
  justify-content: center;
  margin-bottom: 1rem;
}

/* 팝업 중앙의 원형 + 버튼 */
.center {
  width: 60px;
  aspect-ratio: 1;
  background-color: #5c40b1;
  color: white;
  font-size: 2rem;
  line-height: 60px;
  text-align: center;
  border-radius: 50%;
}

thead {
  background-color: #d8d0ec;
  font-weight: bold;
  text-align: left;
}

.fields {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-bottom: 1rem;
}

.fields input {
  padding: 0.6rem;
  border-radius: 10px;
  border: none;
}

.submit {
  background-color: #5c40b1;
  color: white;
  border: none;
  padding: 0.6rem 1.2rem;
  border-radius: 8px;
  cursor: pointer;
}

.close {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background: transparent;
  font-size: 1.5rem;
  border: none;
  cursor: pointer;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 1rem;
  gap: 0.5rem;
}

.pagination button {
  background-color: #eee;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  cursor: pointer;
  font-weight: bold;
}

.pagination button.active {
  background-color: #5c40b1;
  color: white;
}

.menu-btn {
  background: none;
  border: none;
  font-size: 1.7rem;
  color: #5c40b1;
  cursor: pointer;
  padding: 0 8px;
  border-radius: 50%;
  transition: background 0.15s;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.menu-btn:hover {
  background: #ede8fa;
}

.menu-popup {
  position: fixed; /* 기존 absolute에서 fixed로 변경 */
  /* top, left는 동적으로 할당 */
  background: #fff;
  border: 1px solid #e0d6f7;
  border-radius: 12px;
  box-shadow: 0 6px 24px rgba(95,75,139,0.13);
  z-index: 1000; /* 더 높게 */
  min-width: 110px;
  display: flex;
  flex-direction: column;
  animation: fadeInMenu 0.18s;
}

@keyframes fadeInMenu {
  from { opacity: 0; transform: translateY(-8px);}
  to   { opacity: 1; transform: translateY(0);}
}

.delete-btn {
  background: none;
  color: #e74c3c;
  border: none;
  border-radius: 0 0 12px 12px;
  padding: 0.7rem 1rem 0.7rem 1.2rem;
  font-weight: bold;
  text-align: left;
  cursor: pointer;
  transition: background 0.15s;
}

.modify-btn {
  background: none;
  color: #3498db;
  border: none;
  border-radius: 12px 12px 0 0;
  padding: 0.7rem 1rem 0.7rem 1.2rem;
  font-weight: bold;
  text-align: left;
  cursor: pointer;
  transition: background 0.15s;
}

.modify-btn:hover {
  background: #e8f4f8;
}

.delete-btn:hover {
  background: #fbeaea;
}

.table-search {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.table-search input {
  padding: 0.4rem 0.8rem;
  border-radius: 6px;
  border: 1px solid #ccc;
}

thead tr th:first-child {
  border-top-left-radius: 12px;
}
thead tr th:last-child {
  border-top-right-radius: 12px;
}

.score {
  text-align: center;
  font-weight: bold;
}
</style>
