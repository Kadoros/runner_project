<template>
  <StudentInfoPopup
    :student="student"
    :isModal="false"
    @updated="val => student = { ...val }"
  />
</template>

<script setup>
import { ref, onMounted } from 'vue'
import StudentInfoPopup from '../components/StudentInfoPopup.vue'
import api from '../utils/axios.js'

const student = ref({
  user_id: '',
  first_name: '',
  sur_name: '',
  phone_number: '',
  gender: '',
  date_of_birth: ''
})

async function fetchStudent() {
  try {
    const res = await api.get('/student/me')
    const data = { ...res.data }
    if (data.gender) data.gender = data.gender.toLowerCase()
    student.value = data
  } catch (e) {
    // 에러 처리
  }
}
onMounted(fetchStudent)
</script>