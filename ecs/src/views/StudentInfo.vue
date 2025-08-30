<template>
  <header class="header">
    <HeaderBar/>
  </header>
  <div>
    <StudentInfoCoach v-if="userRole === 'coach'" />
    <StudentInfoStudent v-else />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import StudentInfoCoach from '../components/StudentInfoCoach.vue'
import StudentInfoStudent from '../components/StudentInfoStudent.vue'
import HeaderBar from '../components/HeaderBar.vue'

const userRole = ref(localStorage.getItem('role') || '')
</script>