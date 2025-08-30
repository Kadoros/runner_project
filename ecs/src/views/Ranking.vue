<template>
  <div class="results">
    <header class="header">
      <HeaderBar/>
    </header>
    <main>
      <div class="event-chips">
        <button
          v-for="event in EVENT_CATEGORIES"
          :key="event.id"
          :class="['event-chip', { active: selectedEvent === event.id }]"
          @click="selectEvent(event.id)"
          :disabled="loading"
        >
          {{ event.label }}
        </button>
      </div>
      <div class="table-container">
        <h2 class="section-title">{{ selectedEventLabel }} Ranking</h2>
        <div class="table-search">
          <input type="text" placeholder="Search Student..." v-model="search" />
          <button v-if="isCoach" class="update-btn" @click="updateRankings" :disabled="updating">
            {{ updating ? 'Updating...' : 'Update Rankings' }}
          </button>
        </div>
        <div class="table-wrapper">
          <div v-if="loading" class="loading">Loading rankings...</div>
          <table v-else>
            <thead>
              <tr>
                <th style="width:60px;">Rank</th>
                <th>Student Name</th>
                <th v-if="isCoach" style="width:40px;"></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(record, idx) in pagedResults" :key="record.id">
                <td style="font-weight:bold;">{{ idx + 1 + (currentPage-1)*pageSize }}</td>
                <td>{{ record.studentName }}</td>
                <td v-if="isCoach">
                  <button class="menu-btn" @click="openMenu(record)">
                    <span class="dots">⋮</span>
                  </button>
                </td>
              </tr>
              <tr v-if="!loading && pagedResults.length === 0">
                <td :colspan="isCoach ? 5 : 4" style="text-align: center; color: #666;">
                  No rankings found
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
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import HeaderBar from '../components/HeaderBar.vue'
import { EVENT_CATEGORIES, getCategoryLabel } from '../utils/eventCategories.js'
import axios from '../utils/axios.js'

const selectedEvent = ref(EVENT_CATEGORIES[0].id)
const search = ref('')
const currentPage = ref(1)
const pageSize = 10
const loading = ref(false)
const updating = ref(false)

// 실제 role을 localStorage에서 가져오기
const userRole = ref(localStorage.getItem('role') || '')
const isCoach = computed(() => userRole.value === 'coach')

// API에서 받아온 데이터
const allResults = ref([])

// 선택된 이벤트의 랭킹 데이터 로드
async function loadRankings(contentType) {
  loading.value = true
  try {
    const response = await axios.get(`/rankings/content_type/${contentType}`)
    allResults.value = response.data.map((item, index) => ({
      id: item.id || index + 1,
      studentName: item.student_name || item.name,
      eventId: contentType,
      time: item.record || item.time,
      // 추가 필드들이 있다면 여기에 매핑
    }))
  } catch (error) {
    console.error('Error loading rankings:', error)
    allResults.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadRankings(selectedEvent.value)
})

const selectedEventLabel = computed(() => {
  return getCategoryLabel(selectedEvent.value)
})

const filteredResults = computed(() => {
  return allResults.value.filter(r =>
    r.studentName.toLowerCase().includes(search.value.toLowerCase())
  )
})

const pagedResults = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredResults.value.slice(start, start + pageSize)
})

const totalPages = computed(() =>
  Math.ceil(filteredResults.value.length / pageSize)
)

function setPage(page) {
  currentPage.value = page
}

async function selectEvent(eventId) {
  selectedEvent.value = eventId
  currentPage.value = 1
  await loadRankings(eventId)
}

// 랭킹 강제 업데이트 함수
async function updateRankings() {
  if (!isCoach.value) return
  
  updating.value = true
  try {
    await axios.post('/rankings/update')
    // Reload rankings for currently selected event after update
    await loadRankings(selectedEvent.value)
  } catch (error) {
    console.error('Error updating rankings:', error)
    alert('Failed to update rankings. Please try again.')
  } finally {
    updating.value = false
  }
}

function openMenu(record) {
}
</script>

<style scoped>
.results {
  font-family: 'Segoe UI', sans-serif;
  color: #333;
  background: white;
}
main {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 2rem 0;
}
.event-chips {
  display: flex;
  gap: 18px;
  margin: 1.2rem 0 1.5rem 0;
  justify-content: flex-start;
  flex-wrap: wrap;
  width: 100%;
  max-width: 960px;
}
.event-chip {
  min-width: 120px;
  padding: 18px 32px;
  border-radius: 999px;
  background: #ede8fa;
  color: #5c40b1;
  font-weight: bold;
  font-size: 1.08rem;
  border: none;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
  box-shadow: 0 2px 8px rgba(95,75,139,0.07);
  outline: none;
}
.event-chip:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.event-chip.active,
.event-chip:hover:not(:disabled),
.event-chip:focus:not(:disabled) {
  background: #5c40b1;
  color: #fff;
}
.loading {
  text-align: center;
  padding: 2rem;
  color: #666;
  font-size: 1.1rem;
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
  gap: 1rem;
}
.table-search input {
  padding: 0.4rem 0.8rem;
  border-radius: 6px;
  border: 1px solid #ccc;
  flex: 1;
}
.update-btn {
  background: #5c40b1;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  cursor: pointer;
  font-weight: bold;
  transition: background-color 0.15s;
}
.update-btn:hover:not(:disabled) {
  background: #4a2f94;
}
.update-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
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
.menu-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 0;
}
.dots {
  font-size: 1.6rem;
  color: #5c40b1;
  line-height: 1;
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
</style>