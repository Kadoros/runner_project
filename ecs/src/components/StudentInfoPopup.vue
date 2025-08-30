<!-- filepath: src/components/StudentInfoPopup.vue -->
<template>
  <div class="student-info-popup" :class="{ modal: isModal }">
    <div class="popup-content">
      <button v-if="isModal" class="close-btn" @click="$emit('close')">&times;</button>
      <div class="info-title">Student Information</div>
      <div class="info-fields">
        <div class="info-row">
          <div class="info-col">
            <div class="info-label">Student ID</div>
            <input class="info-input" v-model="editStudent.user_id" readonly />
          </div>
          <div class="info-col">
            <div class="info-label">Phone No.</div>
            <input class="info-input" v-model="editStudent.phone_number" />
          </div>
        </div>
        <div class="info-row">
          <div class="info-col">
            <div class="info-label">Firstname</div>
            <input class="info-input" v-model="editStudent.first_name" />
          </div>
          <div class="info-col">
            <div class="info-label">Gender</div>
            <select class="info-input" v-model="editStudent.gender">
              <option disabled value="">Gender | Male | Female</option>
              <option value="male">Male</option>
              <option value="female">Female</option>
            </select>
          </div>
        </div>
        <div class="info-row">
          <div class="info-col">
            <div class="info-label">Surname</div>
            <input class="info-input" v-model="editStudent.sur_name" />
          </div>
          <div class="info-col">
            <div class="info-label">Date of Birth</div>
            <input class="info-input" type="date" v-model="editStudent.date_of_birth" />
          </div>
        </div>
        <!-- Score field - only visible for coaches -->
        <div v-if="userRole === 'coach'" class="info-row score-row">
          <div class="info-col">
            <div class="info-label">Score</div>
            <input class="info-input" type="number" v-model="editStudent.score" />
          </div>
        </div>
      </div>
      <button
        class="edit-btn"
        :disabled="!isChanged"
        @click="updateStudent"
      >Update</button>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import api from '../utils/axios.js'

const userRole = ref(localStorage.getItem('role') || '')

const props = defineProps({
  student: Object,
  isModal: Boolean // true for modal, false for full page
})
const emit = defineEmits(['close', 'updated'])

const editStudent = ref({ ...props.student })

watch(() => props.student, (val) => {
  editStudent.value = { ...val }
})

const isChanged = computed(() => {
  const basicChanges = (
    props.student.first_name !== editStudent.value.first_name ||
    props.student.sur_name !== editStudent.value.sur_name ||
    props.student.phone_number !== editStudent.value.phone_number ||
    props.student.gender !== editStudent.value.gender ||
    props.student.date_of_birth !== editStudent.value.date_of_birth
  )
  
  const scoreChange = userRole.value === 'coach' && 
    props.student.score !== editStudent.value.score
    
  return basicChanges || scoreChange
})

async function updateStudent() {
  try {
    console.log('Updating student:', editStudent.value)
    const changedFields = {}
    for (const key in editStudent.value) {
      if (editStudent.value[key] !== props.student[key]) {
        changedFields[key] = editStudent.value[key]
      }
    }
    console.log('Changed Fields:', changedFields)
    changedFields.user_id = editStudent.value.user_id
    if (Object.keys(changedFields).length <= 1) return
    const res = await api.post('/update_fields', changedFields)
    if (res.status !== 200) {
      throw new Error('Failed to update student information')
    }

    // emit updated event with the new student data

    emit('updated', { ...editStudent.value })
    if (props.isModal) emit('close')
  } catch (e) {
    // Error handling
  }
}
</script>

<style scoped>
.student-info-popup {
  background: #f5f3fa;
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding-top: 3rem;
}
.student-info-popup.modal {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.18);
  z-index: 2000;
  min-height: unset;
  padding-top: 0;
  align-items: center;
}
.popup-content {
  background: #e6e1f0;
  border-radius: 20px;
  padding: 2.2rem 2.5rem 2.5rem 2.5rem;
  min-width: 420px;
  max-width: 520px;
  box-shadow: 0 4px 16px rgba(95,75,139,0.10);
  width: 100%;
  position: relative;
}
.close-btn {
  position: absolute;
  top: 1.2rem;
  right: 1.2rem;
  background: transparent;
  border: none;
  font-size: 2rem;
  color: #5c40b1;
  cursor: pointer;
}
.info-title { font-size: 1.3rem; font-weight: bold; margin-bottom: 1.2rem; }
.info-fields { margin-top: 1.2rem; display: flex; flex-direction: column; gap: 1.1rem; }
.info-row { display: flex; gap: 2rem; margin-bottom: 0.2rem; }
.info-col { flex: 1; display: flex; flex-direction: column; gap: 0.4rem; }
.info-label { font-weight: bold; color: #333; font-size: 1rem; margin-bottom: 0.1rem; }
.info-input { width: 100%; padding: 0.5rem 1rem; border-radius: 12px; border: none; background: #fff; color: #5c40b1; font-size: 1rem; font-weight: 500; outline: none; box-sizing: border-box; }
.info-input[readonly] { background: #fff; color: #5c40b1; cursor: default; }
.score-row { justify-content: center; }
.score-row .info-col { max-width: 300px; }
.edit-btn { margin-top: 2.2rem; width: 100%; padding: 0.8rem 0; background: #5c40b1; color: #fff; font-size: 1.1rem; font-weight: bold; border: none; border-radius: 12px; cursor: pointer; transition: background 0.18s; }
.edit-btn:disabled { background: #b3a1e6; cursor: not-allowed; }
</style>