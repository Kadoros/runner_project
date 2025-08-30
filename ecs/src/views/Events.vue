<template>
  <div class="events">
    <header class="header">
      <HeaderBar/>
    </header>

    <main>
      <div class="table-container">
        <h2 class="section-title">Events Schedule</h2>
        <div class="table-search">
          <input type="text" placeholder="Search..." v-model="search" />
          <button v-if="userRole === 'coach'" class="add-icon" @click="showPopup = true">+</button>
        </div>

        <div class="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Event ID</th>
                <th>Event Category</th>
                <th v-if="userRole === 'coach'"></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(event, idx) in pagedEvents" :key="event.id">
                <td>{{ formatDate(event.date) }}</td>
                <td>{{ event.event_id }}</td>
                <td class="categorys">{{ event.event_category.join(', ') }}</td>
                <td v-if="userRole === 'coach'" style="position:relative;">
                  <button class="menu-btn" @click="openMenu(idx)">⋮</button>
                  <div v-if="menuOpenIndex === idx" class="menu-popup">
                    <button class="modify-btn" @click="modifyEvent(idx)">Modify</button>
                    <button class="delete-btn" @click="deleteEvent(idx)">Delete</button>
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
        <h2>{{ isEditMode ? 'Modify Event' : 'Add Events' }}</h2>
        <button class="close" @click="closePopup">&times;</button>
        <div class="form">
          <div class="fields">
            <input
              type="date"
              v-model="form.date"
              class="date-input"
              placeholder="Date"
            />
            <input v-model="form.event_id" placeholder="Event Id" />
            <!-- Event Category 드롭다운 -->
            <select
              v-model="selectedCategory"
              class="category-select"
              @change="addCategory"
            >
              <option disabled value="">종목 선택</option>
              <option v-for="cat in categoryOptions" :key="cat" :value="cat">{{ cat }}</option>
            </select>
            <div class="category-tags">
              <span
                v-for="(cat, idx) in form.event_category"
                :key="cat"
                class="category-tag"
              >
                {{ cat }}
                <button class="remove-tag" @click="removeCategory(idx)" type="button">&times;</button>
              </span>
            </div>
            </div> 
          <button 
            class="submit" 
            @click="isEditMode ? updateEvent() : addEvent()"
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

const showPopup = ref(false)
const isEditMode = ref(false)
const editingEventIndex = ref(-1)
const originalEvent = ref({})
const search = ref('')
const currentPage = ref(1)
const pageSize = 10

const form = ref({ date: '', event_id: '', event_category: []})

const selectedCategory = ref('')

// 공통 카테고리 사용
const categoryOptions = EVENT_CATEGORIES.map(cat => cat.label)

const showMessage = ref(false)
const messageContent = ref('')
function afterPopupConfirm() {
  showMessage.value = false
}

const events = ref([])

const userRole = ref(localStorage.getItem('role') || '')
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

async function deleteEvent(idx) {
  try {
    // post 요청을 통해 이벤트 정보 삭제
    const eventId = events.value[idx].event_id
    if (!eventId) {
      console.error('이벤트 ID가 없습니다.')
      closeMenu()
      return
    }
    const res = await api.post(`/delete_event/${eventId}`)
  } catch (e) {
    // 에러 처리 (예: alert('이벤트 정보를 삭제하지 못했습니다.'))
    console.error('이벤트 정보 삭제 실패:', e)
    closeMenu()
    return
  }
  events.value.splice(idx, 1)
  closeMenu()
}

function modifyEvent(idx) {
  const event = pagedEvents.value[idx]
  isEditMode.value = true
  editingEventIndex.value = idx
  
  // 원본 데이터 저장 (변경사항 추적용)
  originalEvent.value = {
    date: event.date,
    event_id: event.event_id,
    event_category: [...event.event_category]
  }
  
  // 폼에 기존 데이터 채우기
  form.value = {
    date: event.date,
    event_id: event.event_id,
    event_category: [...event.event_category]
  }
  
  showPopup.value = true
  closeMenu()
}

async function updateEvent() {
  if (!hasChanges.value) {
    messageContent.value = 'No changes detected'
    showMessage.value = true
    return
  }

  try {
    // 변경된 필드만 포함하는 객체 생성
    const eventData = {}
    
    if (form.value.date !== originalEvent.value.date) {
      eventData.date = form.value.date
    }
    
    if (form.value.event_id !== originalEvent.value.event_id) {
      eventData.event_id = form.value.event_id
    }
    
    // 배열 비교
    const arraysEqual = (a, b) => {
      if (a.length !== b.length) return false
      const sortedA = [...a].sort()
      const sortedB = [...b].sort()
      return sortedA.every((val, i) => val === sortedB[i])
    }
    
    if (!arraysEqual(form.value.event_category, originalEvent.value.event_category)) {
      eventData.event_category = form.value.event_category
    }
    
    const originalEvent_actual = pagedEvents.value[editingEventIndex.value]
    const res = await api.put(`/update_event/${originalEvent_actual.event_id}`, eventData)
    
    // 로컬 상태 업데이트
    const actualIndex = events.value.findIndex(e => e.event_id === originalEvent_actual.event_id)
    if (actualIndex !== -1) {
      events.value[actualIndex] = { ...events.value[actualIndex], ...eventData }
    }
    
    closePopup()
    messageContent.value = 'Event updated successfully'
    showMessage.value = true
  } catch (error) {
    console.error('Error updating event:', error)
    messageContent.value = 'Failed to update event'
    showMessage.value = true
  }
}

function closePopup() {
  showPopup.value = false
  isEditMode.value = false
  editingEventIndex.value = -1
  originalEvent.value = {}
  // 폼 초기화
  form.value = { date: '', event_id: '', event_category: [] }
  selectedCategory.value = ''
}

function addCategory() {
  if (
    selectedCategory.value &&
    !form.value.event_category.includes(selectedCategory.value)
  ) {
    form.value.event_category.push(selectedCategory.value)
    selectedCategory.value = ''
  }
}
function removeCategory(idx) {
  form.value.event_category.splice(idx, 1)
}

const filteredEvents = computed(() => {
  const keyword = search.value.toLowerCase()
  return events.value.filter(e => {
    return (
      String(e.eventId).toLowerCase().includes(keyword) ||
      String(e.date).toLowerCase().includes(keyword) ||
      String(e.categories).some(cat => cat.toLowerCase().includes(keyword))
    )
  })
})

const pagedEvents = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredEvents.value.slice(start, start + pageSize)
})

const totalPages = computed(() =>
  Math.ceil(filteredEvents.value.length / pageSize)
)

// 변경사항이 있는지 확인
const hasChanges = computed(() => {
  if (!isEditMode.value) return false
  
  // 배열 비교 함수
  const arraysEqual = (a, b) => {
    if (a.length !== b.length) return false
    const sortedA = [...a].sort()
    const sortedB = [...b].sort()
    return sortedA.every((val, i) => val === sortedB[i])
  }
  
  return (
    form.value.date !== originalEvent.value.date ||
    form.value.event_id !== originalEvent.value.event_id ||
    !arraysEqual(form.value.event_category, originalEvent.value.event_category || [])
  )
})

function setPage(page) {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
  }
}

function formatDate(date) {
  const [y, m, d] = date.split('-')
  return `${d} / ${m} / ${y}`
}

async function addEvent() {
  // coach role만 이벤트 추가 가능
  if (userRole.value !== 'coach') {
    messageContent.value = 'You do not have permission to add events.'
    showMessage.value = true
    return
  }

  if (!form.value.date || !form.value.event_id || form.value.event_category.length === 0) {
    messageContent.value = 'Please fill in all fields.'
    showMessage.value = true
    return
  }

  try {
    const res = await api.post('/add_event', {
      date: form.value.date,
      event_id: form.value.event_id,
      event_category: form.value.event_category.join(',')
    })
    showPopup.value = false
    fetchEvents() // Call to fetch newly added event
  } catch (e) {
    console.error('Failed to add event:', e)
    messageContent.value = 'Failed to add event.'
    showMessage.value = true
  }
}

async function fetchEvents() {
  try {
    const res = await api.get('/events') // Backend endpoint
    events.value = res.data
    // Split all event_category in events by comma and store in categories array
    events.value = events.value.map(event => {
      return {
        ...event,
        event_category: event.event_category ? event.event_category.split(',') : []
      }
    })
  } catch (e) {
    // Error handling (e.g., alert('Failed to load events'))
    events.value = []
    messageContent.value = 'Failed to load events.'
    console.error('Error loading events:', e)
  }
}

onMounted(fetchEvents)

</script>

<style scoped>
.events {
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
  vertical-align: top;
}

.categories {
  font-weight: bold;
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

.date-input {
  padding: 0.6rem 1rem;
  border-radius: 12px;
  border: none;
  background: #f7f5fc;
  font-size: 1.05rem;
  color: #5c40b1;
  outline: none;
  box-shadow: 0 2px 8px rgba(95,75,139,0.08);
  transition: box-shadow 0.18s, border 0.18s;
  margin-bottom: 0.2rem;
}

.date-input:focus {
  box-shadow: 0 4px 16px rgba(95,75,139,0.18);
  border: 1.5px solid #b3a1e6;
  background: #ede8fa;
}

.date-input::-webkit-calendar-picker-indicator {
  filter: invert(35%) sepia(60%) saturate(400%) hue-rotate(210deg);
  cursor: pointer;
  opacity: 0.8;
  transition: opacity 0.15s;
}
.date-input:hover::-webkit-calendar-picker-indicator {
  opacity: 1;
}

.category-select {
  padding: 0.6rem 1rem;
  border-radius: 12px;
  border: none;
  background: #f7f5fc;
  font-size: 1.05rem;
  color: #5c40b1;
  outline: none;
  box-shadow: 0 2px 8px rgba(95,75,139,0.08);
  transition: box-shadow 0.18s, border 0.18s;
  margin-bottom: 0.2rem;
  appearance: none;
  -webkit-appearance: none;
  font-weight: 500;
  cursor: pointer;
  position: relative;
}

.category-select:focus {
  box-shadow: 0 4px 16px rgba(95,75,139,0.18);
  border: 1.5px solid #b3a1e6;
  background: #ede8fa;
}

.category-select option {
  background: #ede8fa;
  color: #5c40b1;
  font-weight: 500;
  border-radius: 8px;
  padding: 0.5rem;
}
.category-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 0.5rem;
}
.category-tag {
  background: #d8d0ec;
  color: #5c40b1;
  border-radius: 16px;
  padding: 0.3rem 1.1rem 0.3rem 0.9rem;
  font-size: 1rem;
  display: flex;
  align-items: center;
  font-weight: 600;
  box-shadow: 0 2px 8px rgba(95,75,139,0.10);
  position: relative;
  border: 1px solid #b3a1e6;
}
.remove-tag {
  background: none;
  border: none;
  color: #e74c3c;
  font-size: 1.1rem;
  margin-left: 0.4rem;
  cursor: pointer;
  padding: 0;
  line-height: 1;
  transition: color 0.15s;
}
.remove-tag:hover {
  color: #b30000;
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

</style>