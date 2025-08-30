<template>
  <div class="signup-container">
    <div class="logo-section">
      <img src="@/assets/bears-logo.png" alt="Bears Logo" class="logo" />
      <div class="coach-text">Track and Field Coach Sign Up</div>
      <small class="password-note">
        Passwords must contain uppercase letters, lowercase letters, numbers, and symbols.
      </small>
    </div>

    <div class="form-section">
      <h2>Sign Up Information</h2>

      <select v-model="role">
        <option disabled value="">role | Coach | Student</option>
        <option value="coach">Coach</option>
        <option value="student">Student</option>
      </select>
      <input type="text" placeholder="ID" v-model="id" />
      <input type="password" placeholder="Password" v-model="password" />
      <input type="text" placeholder="FirstName" v-model="first_name" />
      <input type="text" placeholder="SurName" v-model="sur_name" />
      <input type="text" placeholder="Phone Number | XXX-XXXX-XXXX" v-model="pn" />
      <input type="text" placeholder="DOB | YYYY-MM-DD" v-model="dob" />
      <select v-model="gender">
        <option disabled value="">Gender | Male | Female</option>
        <option value="male">Male</option>
        <option value="female">Female</option>
      </select>
      <input
        v-if="role === 'coach'"
        type="text"
        placeholder="Access Code"
        v-model="access_code"
      />
      <button @click="signUp">Sign Up</button>
    </div>

    <MessagePopup
      :visible="showMessage"
      :message="messageContent"
      @close="showMessage = false"
      @confirm="afterPopupConfirm"
    />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import MessagePopup from '../components/MessagePopup.vue'
import { useRouter } from 'vue-router'

const id = ref('')
const password = ref('')
const first_name = ref('')
const sur_name = ref('')
const pn = ref('')
const dob = ref('')
const gender = ref('')
const role = ref('student'); // Default role set to 'student'
const access_code = ref(''); // Access code for coaches, can be empty for students

const result = ref(false);

const showMessage = ref(false)
const messageContent = ref('')
const router = useRouter()

const signUp = async () => {

  // XXX-XXXX-XXXX 형식 체크
  const phonePattern = /^\d{3}-\d{4}-\d{4}$/;
  if (!phonePattern.test(pn.value)) {
    messageContent.value = '전화번호를 XXX-XXXX-XXXX 형식으로 입력해 주세요.';
    showMessage.value = true;
    return;
  }

  // YYYY-MM-DD 형식 체크 (1900~2099년, 01~12월, 01~31일)
  const dobPattern = /^(19|20)\d{2}\-(0[1-9]|1[0-2])\-(0[1-9]|[12][0-9]|3[01])$/;
  if (!dobPattern.test(dob.value)) {
    messageContent.value = '생년월일을 YYYY.MM.DD 형식으로 입력해 주세요.';
    showMessage.value = true;
    return;
  }

  const payload = {
    user_id: id.value,
    password: password.value,
    first_name: first_name.value,
    sur_name: sur_name.value,
    role: role.value,
    pn: pn.value,
    dob: dob.value,
    gender: gender.value,
    access_code: access_code.value
  }

  try {
    const response = await axios.post('http://localhost:8000/signup', payload)

    result.value = response.status == 200;
    if (result.value) {
      messageContent.value = '회원가입이 완료되었습니다!'
    } else {
      messageContent.value = '회원가입에 실패했습니다.'
    }
  } catch (error) {
    messageContent.value = '회원가입 중 오류가 발생했습니다.'
  }

  showMessage.value = true
}

function afterPopupConfirm() {
  if (result.value == true){
    router.push(`/`)
  }
  showMessage.value = false
}
</script>

<style scoped>
.signup-container {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 60px;
  gap: 60px;
  font-family: 'Arial', sans-serif;
  min-height: 100vh; /* 화면 전체 높이 확보 */
  height: 100vh;     /* 세로 중앙 정렬 */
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

.coach-text {
  margin-top: 20px;
  background-color: #5f4b8b;
  color: white;
  padding: 10px 20px;
  border-radius: 8px;
  font-weight: bold;
  text-align: center;
}

.password-note {
  font-size: 0.75em;
  margin-top: 8px;
  text-align: center;
  color: #777;
}

.form-section {
  background: #f9f9f9;
  border-radius: 12px;
  padding: 30px 40px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  min-width: 300px;
  min-height: 600px; /* 폼 높이 넉넉하게 */
}

.form-section h2 {
  margin-bottom: 20px;
}

input,
select {
  width: 100%;
  padding: 12px;
  margin-bottom: 15px;
  border: none;
  border-radius: 8px;
  background-color: #e0dff0;
}

button {
  width: 100%;
  padding: 12px;
  background-color: #5f4b8b;
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: bold;
  cursor: pointer;
}
</style>
