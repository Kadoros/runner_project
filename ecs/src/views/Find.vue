<template>
  <div class="find-account-container">
    <div class="logo-section">
      <img src="@/assets/bears-logo.png" alt="Bears Logo" class="logo" />
      <div class="find-title">Track and Field<br />Find {{ activeTab }}</div>
    </div>
    <div class="find-form-section">
      <div class="tab-row">
        <button :class="{active: activeTab==='ID'}" @click="activeTab='ID'">ID</button>
        <button :class="{active: activeTab==='PASSWORD'}" @click="activeTab='PASSWORD'">PASSWORD</button>
      </div>
      <div class="find-form-wrapper">
        <div v-show="activeTab==='ID'" class="find-form">
          <h2>Find ID</h2>
          <input
            type="text"
            placeholder="First Name"
            v-model="findIdForm.firstName"
            class="input"
          />
          <input
            type="text"
            placeholder="Sur Name"
            v-model="findIdForm.surName"
            class="input"
          />
          <div class="row">
            <div class="select-group">
              <label>Year</label>
              <select v-model="findIdForm.birthYear" class="select">
                <option disabled value="">Year</option>
                <option v-for="y in years" :key="y" :value="y">{{ y }}</option>
              </select>
            </div>
            <div class="select-group">
              <label>Born</label>
              <select v-model="findIdForm.birthMonth" class="select">
                <option disabled value="">Month</option>
                <option v-for="(m, i) in months" :key="i" :value="m">{{ m }}</option>
              </select>
            </div>
            <div class="select-group">
              <label>On</label>
              <select v-model="findIdForm.birthDay" class="select">
                <option disabled value="">Day</option>
                <option v-for="d in 31" :key="d" :value="d">{{ d }}</option>
              </select>
            </div>
          </div>
          <button class="find-btn" @click="findId">Find ID</button>
        </div>
        <div v-show="activeTab==='PASSWORD'" class="find-form">
          <h2>Find Password</h2>
          <input
            type="text"
            placeholder="ID"
            v-model="findPwForm.id"
            class="input"
          />
          <input
            type="text"
            placeholder="First Name"
            v-model="findPwForm.firstName"
            class="input"
          />
          <input
            type="text"
            placeholder="Sur Name"
            v-model="findPwForm.surName"
            class="input"
          />
          <div class="row">
            <div class="select-group">
              <label>Year</label>
              <select v-model="findPwForm.birthYear" class="select">
                <option disabled value="">Year</option>
                <option v-for="y in years" :key="y" :value="y">{{ y }}</option>
              </select>
            </div>
            <div class="select-group">
              <label>Born</label>
              <select v-model="findPwForm.birthMonth" class="select">
                <option disabled value="">Month</option>
                <option v-for="(m, i) in months" :key="i" :value="m">{{ m }}</option>
              </select>
            </div>
            <div class="select-group">
              <label>On</label>
              <select v-model="findPwForm.birthDay" class="select">
                <option disabled value="">Day</option>
                <option v-for="d in 31" :key="d" :value="d">{{ d }}</option>
              </select>
            </div>
          </div>
          <button class="find-btn" @click="findPassword">Find Password</button>
        </div>
      </div>
      <button class="back-btn" @click="goLogin">← Back to Login</button>
      <MessagePopup
        :visible="showMessage"
        :message="messageContent"
        @close="showMessage = false"
      />
      <div v-if="showResetPopup" class="reset-popup-overlay">
        <div class="reset-popup">
          <h3>Password Reset</h3>
          <input
            type="password"
            v-model="resetPw"
            placeholder="New Password"
            class="input"
          />
          <input
            type="password"
            v-model="resetPwConfirm"
            placeholder="Confirm New Password"
            class="input"
          />
          <button class="find-btn" @click="resetPassword">Confirm</button>
          <button class="close-btn" @click="showResetPopup = false">Close</button>
          <div v-if="resetPwError" class="pw-error">{{ resetPwError }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import MessagePopup from '../components/MessagePopup.vue'
import api from '../utils/axios'

const router = useRouter()
const route = useRoute()
const activeTab = ref(route.query.tab === 'PASSWORD' ? 'PASSWORD' : 'ID')
watch(() => route.query.tab, (val) => {
  if (val === 'PASSWORD' || val === 'ID') activeTab.value = val
})

const months = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'
]

const years = Array.from({ length: 100 }, (_, i) => new Date().getFullYear() - i)

const findIdForm = ref({
  firstName: '',
  surName: '',
  birthYear: '',
  birthMonth: '',
  birthDay: ''
})

const findPwForm = ref({
  id: '',
  firstName: '',
  surName: '',
  birthYear: '',
  birthMonth: '',
  birthDay: ''
})

const showMessage = ref(false)
const messageContent = ref('')
const showResetPopup = ref(false)
const resetPw = ref('')
const resetPwConfirm = ref('')
const resetPwError = ref('')
const resetToken = ref('')

function makeDateOfBirth(form) {
  if (!form.birthYear || !form.birthMonth || !form.birthDay) return ''
  const monthNum = (months.indexOf(form.birthMonth) + 1).toString().padStart(2, '0')
  const dayNum = form.birthDay.toString().padStart(2, '0')
  return `${form.birthYear}-${monthNum}-${dayNum}`
}

async function findId() {
  if (
    !findIdForm.value.firstName ||
    !findIdForm.value.surName ||
    !findIdForm.value.birthYear ||
    !findIdForm.value.birthMonth ||
    !findIdForm.value.birthDay
  ) {
    messageContent.value = 'Please enter all information.'
    showMessage.value = true
    return
  }

  const date_of_birth = makeDateOfBirth(findIdForm.value)

  const payload = {
    type: 'ID',
    first_name: findIdForm.value.firstName,
    sur_name: findIdForm.value.surName,
    date_of_birth
  }
  if (!date_of_birth) {
    messageContent.value = 'Please enter your date of birth correctly.'
    showMessage.value = true
    return
  }

  // Send date_of_birth when integrating with actual API
  const res = await api.post('/find', payload)

  if (res.data.error) {
    messageContent.value = res.data.error
    showMessage.value = true
    return
  }

  if (!res.data.user_id) {
    messageContent.value = 'No ID found with the provided information.'
    showMessage.value = true
    return
  }
  // ID search successful
  findIdForm.value.firstName = ''
  findIdForm.value.surName = ''
  findIdForm.value.birthYear = ''
  findIdForm.value.birthMonth = ''
  findIdForm.value.birthDay = ''
  messageContent.value = `ID: [ ${res.data.user_id} ]`
  showMessage.value = true
}

async function findPassword() {
  if (
    !findPwForm.value.id ||
    !findPwForm.value.firstName ||
    !findPwForm.value.surName ||
    !findPwForm.value.birthYear ||
    !findPwForm.value.birthMonth ||
    !findPwForm.value.birthDay
  ) {
    messageContent.value = 'Please enter all information.'
    showMessage.value = true
    return
  }

  const date_of_birth = makeDateOfBirth(findPwForm.value)

  const res = await api.post('/find', {
    type: 'PASSWORD',
    user_id: findPwForm.value.id,
    first_name: findPwForm.value.firstName,
    sur_name: findPwForm.value.surName,
    date_of_birth: date_of_birth
  })

  if (res.data && res.data.error) {
    messageContent.value = res.data.error
    showMessage.value = true
    return
  }

  // Save reset_token
  resetToken.value = res.data.reset_token || ''

  // Show password reset popup if information is correct
  showResetPopup.value = true
  resetPw.value = ''
  resetPwConfirm.value = ''
  resetPwError.value = ''
}

async function resetPassword() {
  resetPwError.value = ''
  if (!resetPw.value || !resetPwConfirm.value) {
    resetPwError.value = '비밀번호를 모두 입력해 주세요.'
    return
  }
  if (resetPw.value !== resetPwConfirm.value) {
    resetPwError.value = '비밀번호가 일치하지 않습니다.'
    return
  }
  if (!resetToken.value) {
    resetPwError.value = '비밀번호 재설정 토큰이 없습니다. 다시 시도해 주세요.'
    return
  }
  // 실제 비밀번호 변경 API 호출
  const res = await api.post('/reset_password', {
    user_id: findPwForm.value.id,
    new_password: resetPw.value,
    reset_token: resetToken.value
  })
  if (res.data && res.data.error) {
    resetPwError.value = res.data.error
    return
  }
  showResetPopup.value = false
  messageContent.value = '비밀번호가 성공적으로 변경되었습니다.'
  showMessage.value = true
  resetToken.value = ''
}

function goLogin() {
  router.push('/')
}
</script>

<style scoped>
.find-account-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 60px;
  gap: 60px;
  font-family: 'Arial', sans-serif;
  min-height: 100vh;
  box-sizing: border-box;
}
.logo-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  max-width: 200px;
}
.logo {
  width: 180px;
  height: 180px;
  object-fit: contain;
}
.find-title {
  margin-top: 20px;
  background-color: #5f4b8b;
  color: white;
  padding: 10px 20px;
  border-radius: 8px;
  font-weight: bold;
  text-align: center;
  font-size: 1.1rem;
  line-height: 1.4;
}
.find-form-section {
  background: #fff;
  border-radius: 12px;
  padding: 30px 40px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  min-width: 340px;
  min-height: 420px;
  max-width: 400px;
  width: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.find-form-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 320px;
}
.find-form {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.tab-row {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}
.tab-row button {
  flex: 1;
  padding: 10px 0;
  border: none;
  border-radius: 8px 8px 0 0;
  background: #e0dff0;
  color: #5f4b8b;
  font-weight: bold;
  cursor: pointer;
  font-size: 1rem;
  transition: background 0.15s;
}
.tab-row button.active {
  background: #5f4b8b;
  color: #fff;
}
.find-form h2 {
  margin-bottom: 18px;
  font-size: 1.2rem;
  font-weight: bold;
}
.input {
  width: 100%;
  padding: 12px;
  margin-bottom: 15px;
  border: none;
  border-radius: 8px;
  background-color: #e0dff0;
}
.row {
  display: flex;
  gap: 18px;
  margin-bottom: 18px;
}
.select-group {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.select-group label {
  font-size: 0.95rem;
  color: #5f4b8b;
  margin-bottom: 4px;
  font-weight: bold;
}
.select {
  width: 100%;
  padding: 12px 16px;
  border: 1.5px solid #b9b3d3;
  border-radius: 12px;
  background-color: #f5f3fa;
  color: #5f4b8b;
  font-size: 1.08rem;
  font-weight: 500;
  appearance: none;
  outline: none;
  box-shadow: 0 2px 8px rgba(95,75,139,0.07);
  transition: border 0.18s, box-shadow 0.18s;
  background-image: url("data:image/svg+xml,%3Csvg width='16' height='10' viewBox='0 0 16 10' fill='none' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M2 2L8 8L14 2' stroke='%235f4b8b' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 12px center;
  background-size: 18px 12px;
}

.select:focus {
  border: 1.5px solid #5f4b8b;
  box-shadow: 0 0 0 2px #e0dff0;
}

.select:hover {
  border: 1.5px solid #7d6bb3;
}

.select option {
  background: #fff;
  color: #5f4b8b;
  font-size: 1.05rem;
}

/* 스크롤바 커스텀 (크롬/엣지) */
.select-group select::-webkit-scrollbar {
  width: 8px;
  background: #ede8fa;
  border-radius: 8px;
}
.select-group select::-webkit-scrollbar-thumb {
  background: #cfc6e6;
  border-radius: 8px;
}

/* 사파리용 드롭다운 화살표 제거 */
.select::-webkit-appearance {
  -webkit-appearance: none;
  appearance: none;
}

.find-btn {
  width: 100%;
  padding: 12px;
  background-color: #5f4b8b;
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: bold;
  cursor: pointer;
  margin-top: 10px;
  font-size: 1.08rem;
  transition: background 0.18s;
}
.find-btn:hover,
.find-btn:focus {
  background-color: #7d6bb3;
}
.back-btn {
  margin: 24px auto 0 auto;
  display: block;
  background: none;
  color: #5f4b8b;
  border: 2px solid #5f4b8b;
  border-radius: 8px;
  padding: 10px 28px;
  font-size: 1rem;
  font-weight: bold;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
}
.back-btn:hover,
.back-btn:focus {
  background: #5f4b8b;
  color: #fff;
}
.reset-popup-overlay {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.18);
  z-index: 3000;
  display: flex;
  align-items: center;
  justify-content: center;
}
.reset-popup {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 6px 24px rgba(95,75,139,0.13);
  padding: 32px 32px 24px 32px;
  min-width: 320px;
  display: flex;
  flex-direction: column;
  align-items: stretch;
  position: relative;
}
.reset-popup h3 {
  margin-bottom: 18px;
  color: #5f4b8b;
  font-size: 1.2rem;
  font-weight: bold;
  text-align: center;
}
.reset-popup .input {
  margin-bottom: 14px;
}
.reset-popup .find-btn {
  margin-top: 8px;
}
.close-btn {
  margin-top: 10px;
  background: none;
  color: #5f4b8b;
  border: none;
  font-size: 1rem;
  cursor: pointer;
  align-self: flex-end;
}
.pw-error {
  color: #e74c3c;
  font-size: 0.98rem;
  margin-top: 8px;
  text-align: center;
}
</style>