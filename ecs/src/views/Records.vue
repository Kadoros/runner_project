<template>
  <div class="records">
    <header class="header">
      <HeaderBar/>
    </header>

    <main>
      <div class="table-container">
        <h2 class="section-title">Records</h2>
        <div class="table-search">
          <input type="text" placeholder="Search..." v-model="search" />
          <button v-if="userRole === 'coach'" class="add-icon" @click="showPopup = true">+</button>
        </div>

        <div class="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Record ID</th>
                <th>Student Name</th>
                <th>Event ID</th>
                <th>Event Type</th>
                <th>Student Record Time</th>
                <th v-if="userRole === 'coach'"></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(record, idx) in pagedRecords" :key="record.id">
                <td>{{ record.record_id }}</td>
                <td>{{ record.student_id }}</td>
                <td>{{ record.event_id }}</td>
                <td>{{ record.event_type }}</td>
                <td>{{ record.time }} </td>
                <td v-if="userRole === 'coach'" style="position:relative;">
                  <button class="menu-btn" @click="openMenu(idx)">⋮</button>
                  <div v-if="menuOpenIndex === idx" class="menu-popup">
                    <button class="modify-btn" @click="modifyRecord(idx)">Modify</button>
                    <button class="delete-btn" @click="deleteRecord(idx)">Delete</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="pagination">
          <button
            v-for="page in totalPages"
            :key="page"
            :class="{ active: currentPage === page }"
            @click="setPage(page)"
          >
            {{ page }}
          </button>
        </div>
      </div>
      
      <div class="popup" v-if="showPopup">
        <h2>{{ isEditMode ? 'Modify Record' : 'Add Record' }}</h2>
        <button class="close" @click="closeAddRecord">&times;</button>
        <div class="form">
          <div class="fields">
            <div class="autocomplete">
              <input
                v-model="studentInput"
                @focus="showStudentList = true"
                @input="showStudentList = true"
                placeholder="Student Name(학생 이름 또는 ID 입력)"
                class="student-autocomplete"
                autocomplete="off"
                :disabled="isEditMode"
              />
              <ul v-if="showStudentList && filteredStudents.length && !isEditMode" class="autocomplete-list">
                <li
                  v-for="stu in filteredStudents"
                  :key="stu.user_id"
                  @mousedown.prevent="selectStudent(stu)"
                >
                  {{ stu.first_name }} {{ stu.sur_name }} : {{ stu.user_id }}
                </li>
              </ul>
            </div>

            <!-- <input v-model="form.student_name" placeholder="Student Name" /> -->
            <!-- EventId 자동완성 -->
            <div class="autocomplete">
              <input
                v-model="eventInput"
                @focus="showEventList = true"
                @input="showEventList = true"
                placeholder="Event Id 입력"
                class="student-autocomplete"
                autocomplete="off"
              />
              <ul v-if="showEventList && filteredEvents.length" class="autocomplete-list">
                <li
                  v-for="ev in filteredEvents"
                  :key="ev.event_id"
                  @mousedown.prevent="selectEvent(ev)"
                >
                  {{ ev.event_id }}
                </li>
              </ul>
            </div>
            <!-- <input v-model="form.event_id" placeholder="Event Id" /> -->
            <select v-model="form.event_type" class="event-type-select">
              <option disabled value="">Select Event Type</option>
              <option v-for="eventType in eventTypeOptions" :key="eventType" :value="eventType">{{ eventType }}</option>
            </select>
            <input v-model="form.time" placeholder="Time(분:초)" />
          </div>
          <button 
            class="submit" 
            @click="isEditMode ? updateRecord() : addRecord()"
            :disabled="isEditMode && !hasChanges"
          >
            {{ isEditMode ? 'Update' : 'Add' }}
          </button>
        </div>
      </div>
    </main>
    <MessagePopup
        :visible="showMessage"
        :message="messageContent"
        @close="showMessage = false"
        @confirm="afterPopupConfirm"
      />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import HeaderBar from '../components/HeaderBar.vue'
import MessagePopup from '../components/MessagePopup.vue'
import api from '../utils/axios.js'
import { EVENT_CATEGORIES } from '../utils/eventCategories.js'

const form = ref({ student_name: '', event_id: '', event_type: '', time: ''})

const userRole = ref(localStorage.getItem('role') || '')

const showMessage = ref(false)
const messageContent = ref('')

const showPopup = ref(false)
const isEditMode = ref(false)
const editingRecordIndex = ref(-1)
const originalRecord = ref({})
const search = ref('')
const currentPage = ref(1)
const pageSize = 10

const records = ref([])
const students = ref([])

const studentInput = ref('')
const showStudentList = ref(false)

const eventInput = ref('')
const showEventList = ref(false)

// 공통 카테고리 사용
const eventTypeOptions = EVENT_CATEGORIES.map(cat => cat.label)

const filteredEvents = computed(() => {
  const keyword = eventInput.value.trim().toLowerCase()
  if (!keyword) return events.value
  return events.value.filter(ev =>
    String(ev.event_id).toLowerCase().includes(keyword)
    // 필요하다면 ev.event_name 등 추가
  )
})

function selectEvent(ev) {
  form.value.event_id = ev.event_id
  eventInput.value = ev.event_id // 필요하다면 `${ev.event_id} ${ev.event_name}` 등으로 표시
  showEventList.value = false
}

const filteredStudents = computed(() => {
  const keyword = studentInput.value.trim().toLowerCase()
  if (!keyword) return students.value
  return students.value.filter(stu =>
    (stu.first_name + ' ' + stu.sur_name).toLowerCase().includes(keyword) ||
    String(stu.user_id).toLowerCase().includes(keyword)
  )
})

function selectStudent(stu) {
  form.value.student_id = stu.user_id
  studentInput.value = `${stu.first_name} ${stu.sur_name}`
  showStudentList.value = false
}

function afterPopupConfirm() {
  showMessage.value = false
}

const filteredRecords = computed(() => {
  const keyword = search.value.toLowerCase()
  return records.value.filter(record =>
    String(record.record_id).toLowerCase().includes(keyword) ||
    String(record.event_id).toLowerCase().includes(keyword) ||
    String(record.student_id).toLowerCase().includes(keyword) ||
    String(record.event_type).toLowerCase().includes(keyword)
  )
})

const pagedRecords = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredRecords.value.slice(start, start + pageSize)
})

const totalPages = computed(() =>
  Math.ceil(filteredRecords.value.length / pageSize)
)

// 변경사항이 있는지 확인
const hasChanges = computed(() => {
  if (!isEditMode.value) return false
  
  return (
    form.value.event_id !== originalRecord.value.event_id ||
    form.value.event_type !== originalRecord.value.event_type ||
    form.value.time !== originalRecord.value.time ||
    studentInput.value !== originalRecord.value.studentName
  )
})

function setPage(page) {
  currentPage.value = page
}

async function fetchStudents() {
  try {
    const res = await api.get('/students') // Backend endpoint
    students.value = res.data
  } catch (e) {
    students.value = []
  }
}

function timeToString(time) {
  if (time === null || time === undefined) return '0:00'
  const minutes = Math.floor(time / 60)
  const seconds = time % 60
  return `${minutes}:${seconds.toString().padStart(2, '0')}`
}

async function fetch() {
  try {
    const res = await api.get('/records') // Backend endpoint
    records.value = res.data

    // Convert time field values to minute:second format
    records.value.forEach(record => {
      if (record.time) {
        record.time = timeToString(record.time)
      } else {
        record.time = '0:00' // Set default value
      }
    })
  } catch (e) {
    // Error handling (e.g., alert('Failed to load records'))
    records.value = []
  }
}

const events = ref([])

async function fetchEvents() {
  try {
    const res = await api.get('/events') // Backend endpoint
    events.value = res.data
  } catch (e) {
    events.value = []
  }
}

onMounted(() => {
  fetch()
  fetchStudents()
  fetchEvents()
})

const menuOpenIndex = ref(null)
const menuPopupPosition = ref({ top: 0, left: 0 })

function openMenu(idx) {
  menuOpenIndex.value = idx
  nextTick(() => {
    // 버튼 위치 계산해서 menu-popup 위치 지정
    const btn = event.target.getBoundingClientRect()
    menuPopupPosition.value = {
      top: btn.bottom + window.scrollY + 4,
      left: btn.right + window.scrollX - 120 // 메뉴 너비만큼 왼쪽으로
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

async function deleteRecord(idx) {
  try {
    // post 요청을 통해 기록 정보 삭제
    const recordId = records.value[idx].record_id
    if (!recordId) {
      console.error('Record ID가 없습니다.')
      closeMenu()
      return
    }
    const res = await api.post(`/delete_record/${recordId}`)
  } catch (e) {
    // 에러 처리 (예: alert('Record 정보를 삭제하지 못했습니다.'))
    console.error('Record 정보 삭제 실패:', e)
    closeMenu()
    return
  }
  records.value.splice(idx, 1)
  closeMenu()
}

function modifyRecord(idx) {
  const record = pagedRecords.value[idx]
  isEditMode.value = true
  editingRecordIndex.value = idx
  
  // 원본 데이터 저장 (변경사항 추적용)
  originalRecord.value = {
    event_id: record.event_id,
    event_type: record.event_type,
    time: record.time,
    studentName: record.student_name || record.student_id
  }
  
  // Fill form with existing data (Record ID is not editable)
  form.value = {
    student_id: record.student_id, // Unchanged value
    student_name: record.student_name || record.student_id,
    event_id: record.event_id,
    event_type: record.event_type,
    time: record.time
  }
  
  // Student 관련 필드 설정
  studentInput.value = record.student_name || record.student_id
  eventInput.value = record.event_id
  
  showPopup.value = true
  closeMenu()
}

async function updateRecord() {
  if (!hasChanges.value) {
    messageContent.value = 'No changes detected'
    showMessage.value = true
    return
  }

  try {
    // 변경된 필드만 포함하는 객체 생성
    const recordData = {}
    
    if (form.value.event_id !== originalRecord.value.event_id) {
      recordData.event_id = form.value.event_id
    }
    
    if (form.value.event_type !== originalRecord.value.event_type) {
      recordData.event_type = form.value.event_type
    }
    
    if (form.value.time !== originalRecord.value.time) {
      // 시간 형식 검증
      if (form.value.time) {
        const parts = form.value.time.split(':')
        if (parts.length === 2) {
          const minutes = parseInt(parts[0], 10)
          const seconds = parseInt(parts[1], 10)
          if (
            !isNaN(minutes) && !isNaN(seconds) &&
            minutes >= 0 && seconds >= 0 && seconds < 60
          ) {
            recordData.time = minutes * 60 + seconds
          } else {
            messageContent.value = 'Time은 mm:ss 형식(예: 2:34)으로 입력하세요.'
            showMessage.value = true
            return
          }
        } else {
          messageContent.value = 'Time은 mm:ss 형식(예: 2:34)으로 입력하세요.'
          showMessage.value = true
          return
        }
      }
    }
    
    // Student name이 변경된 경우 (실제로는 student_id를 업데이트해야 할 수 있음)
    if (studentInput.value !== originalRecord.value.studentName) {
      // 학생 정보가 변경된 경우, student_id를 찾아서 업데이트
      if (form.value.student_id) {
        recordData.student_id = form.value.student_id
      }
    }
    
    const originalRecord_actual = pagedRecords.value[editingRecordIndex.value]
    const res = await api.put(`/update_record/${originalRecord_actual.record_id}`, recordData)
    
    // 로컬 상태 업데이트
    const actualIndex = records.value.findIndex(r => r.record_id === originalRecord_actual.record_id)
    if (actualIndex !== -1) {
      // 시간 필드가 업데이트된 경우 다시 문자열로 변환
      if (recordData.time !== undefined) {
        recordData.time = timeToString(recordData.time)
      }
      records.value[actualIndex] = { ...records.value[actualIndex], ...recordData }
    }
    
    closeAddRecord()
    messageContent.value = 'Record updated successfully'
    showMessage.value = true
  } catch (error) {
    console.error('Error updating record:', error)
    messageContent.value = 'Failed to update record'
    showMessage.value = true 
  }
}

async function addRecord() {
  try {

    if (!form.value.student_id || !form.value.event_id || !form.value.event_type || !form.value.time) {
      messageContent.value = '모든 필드를 입력해주세요.'
      showMessage.value = true
      return
    }

    // 분:초 → 초 변환
    let totalSeconds = 0
    if (form.value.time) {
      const parts = form.value.time.split(':')
      if (parts.length === 2) {
        const minutes = parseInt(parts[0], 10)
        const seconds = parseInt(parts[1], 10)
        if (
          !isNaN(minutes) && !isNaN(seconds) &&
          minutes >= 0 && seconds >= 0 && seconds < 60
        ) {
          totalSeconds = minutes * 60 + seconds
        } else {
          messageContent.value = 'Time은 mm:ss 형식(예: 2:34)으로 입력하세요.'
          showMessage.value = true
          return
        }
      } else {
        messageContent.value = 'Time은 mm:ss 형식(예: 2:34)으로 입력하세요.'
        showMessage.value = true
        return
      }
    }

    const payload = {
      student_id: form.value.student_id,
      event_id: form.value.event_id,
      event_type: form.value.event_type,
      time: totalSeconds
    }

    const res = await api.post('/add_record', payload)

    if (res.status !== 200) {
      messageContent.value = 'Failed to add record: ' + res.data.message
      showMessage.value = true
      return
    }

    res.data.time = timeToString(res.data.time) // Convert to minute:second format
    records.value.push(res.data)

    initInputFields()

    showPopup.value = false
  } catch (error) {
    messageContent.value = 'Error adding record: ' + error.message
    showMessage.value = true
  }
}

function initInputFields() {
  form.value.student_name = ''
  form.value.event_id = ''
  form.value.event_type = ''
  form.value.time = ''
  studentInput.value = ''
  showStudentList.value = false
  eventInput.value = ''
  showEventList.value = false
}

function closeAddRecord() {
  showPopup.value = false
  isEditMode.value = false
  editingRecordIndex.value = -1
  originalRecord.value = {}
  initInputFields()
}

</script>

<style scoped>
.records {
  font-family: 'Segoe UI', sans-serif;
  color: #333;
  background: white;
}

main {
  display: flex;
  justify-content: center;
  padding: 2rem 0;
}

.table-container {
  width: 100%;
  max-width: 960px;
  padding: 0 1rem;
}

.section-title {
  font-size: 1.2rem;
  font-weight: bold;
  margin-bottom: 1rem;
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

.table-wrapper {
  overflow-x: auto;
  background-color: #f2f2f2;
  border-radius: 8px;
}

table {
  width: 100%;
  border-collapse: collapse;
  background: white;
}

thead {
  background-color: #d8d0ec;
  font-weight: bold;
  text-align: left;
}

th, td {
  padding: 1rem;
  border-bottom: 1px solid #e0e0e0;
  text-align: center;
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

.add-icon {
  background-color: #5c40b1;
  color: white;
  font-size: 1.5rem;
  border: none;
  border-radius: 50%;
  width: 36px;
  aspect-ratio: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: pointer;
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

.delete-btn:hover {
  background: #fbeaea;
}

.popup {
  position: fixed;
  top: 15%;
  left: 30%;
  right: 30%;
  background-color: #d8d0ec;
  padding: 2rem;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.3);
  z-index: 10;
}

.popup h2 {
  margin-bottom: 1rem;
}

.fields {
  display: grid;
  gap: 1rem;
  margin-bottom: 1rem;
  grid-template-columns: 1fr;
}

.fields input,
.student-autocomplete,
.event-type-select {
  width: 100%;
  padding: 0.6rem;
  border-radius: 10px;
  border: none;
  background: #f7f5fc;
  font-size: 1rem;
  color: #5c40b1;
  outline: none;
  box-sizing: border-box;
  /* 동일한 높이와 폰트, 패딩 적용 */
}

.submit {
  background-color: #5c40b1;
  color: white;
  border: none;
  padding: 0.6rem 1.2rem;
  border-radius: 8px;
  cursor: pointer;
  transition: background-color 0.15s;
}

.submit:disabled {
  background-color: #ccc;
  cursor: not-allowed;
  opacity: 0.6;
}

.submit:hover:not(:disabled) {
  background-color: #4a2f94;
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

.student-autocomplete {
  width: 100%;
  padding: 0.6rem;
  border-radius: 10px;
  border: none;
  background: #f7f5fc;
  font-size: 1rem;
  color: #5c40b1;
  outline: none;
}

.student-autocomplete:disabled {
  background: #e9ecef;
  color: #6c757d;
  cursor: not-allowed;
}
.autocomplete {
  position: relative;
  width: 100%;
}

.autocomplete-list {
  position: absolute;
  left: 0;
  right: 0;
  top: 100%;
  width: 100%;
  background: #fff;
  border: 1px solid #b3a1e6;
  border-radius: 0 0 10px 10px;
  box-shadow: 0 2px 8px rgba(95,75,139,0.10);
  z-index: 100;
  max-height: 180px;
  overflow-y: auto;
  margin: 0;
  padding: 0;
  list-style: none;
  box-sizing: border-box;
}
.autocomplete-list li {
  padding: 0.6rem 1rem;
  cursor: pointer;
  color: #5c40b1;
  font-weight: 500;
}
.autocomplete-list li:hover {
  background: #ede8fa;
}
</style>
