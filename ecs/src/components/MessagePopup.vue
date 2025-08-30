<!-- components/MessagePopup.vue -->
<template>
  <div class="popup-backdrop" v-if="visible">
    <div class="popup-box">
      <p class="message">{{ message }}</p>
      <button class="confirm-button" @click="handleConfirm">확인</button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  visible: Boolean,
  message: {
    type: String,
    default: '',
  },
})
const emit = defineEmits(['close', 'confirm'])

function handleConfirm () {
  emit('confirm')   // 사용자 정의 이벤트
  emit('close')     // 팝업 닫기
}
</script>

<style scoped>
.popup-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.3);
  z-index: 20;
  display: flex;
  justify-content: center;
  align-items: center;
}

.popup-box {
  background-color: #d8d0ec;
  padding: 2rem;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  min-width: 300px;
  text-align: center;
}

.message {
  font-size: 1.1rem;
  margin-bottom: 1.5rem;
  color: #333;
}

.confirm-button {
  background-color: #5c40b1;
  color: white;
  border: none;
  padding: 0.6rem 1.2rem;
  border-radius: 8px;
  cursor: pointer;
  font-weight: bold;
}

.confirm-button:hover {
  background-color: #4a3391;
}
</style>


