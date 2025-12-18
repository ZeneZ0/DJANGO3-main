<template>
  <div class="login-container">
    <div class="card login-card">
      <div class="card-header bg-primary text-white">
        <h4 class="mb-0">Вход в систему</h4>
      </div>
      <div class="card-body">
        <form @submit.prevent="handleLogin">
          <div class="mb-3">
            <label class="form-label">Имя пользователя</label>
            <input v-model="username" type="text" class="form-control" required autofocus>
          </div>
          <div class="mb-3">
            <label class="form-label">Пароль</label>
            <input v-model="password" type="password" class="form-control" required>
          </div>
          <div v-if="error" class="alert alert-danger">
            {{ error }}
          </div>
          <button type="submit" class="btn btn-primary w-100" :disabled="loading">
            {{ loading ? 'Вход...' : 'Войти' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';
import { useRouter } from 'vue-router'; // Use composable in Vue 3
import { ref } from 'vue';

export default {
  name: 'LoginView',
  setup() {
    const router = useRouter(); // Correct way to access router in setup
    const username = ref('');
    const password = ref('');
    const error = ref('');
    const loading = ref(false);

    const handleLogin = async () => {
      loading.value = true;
      error.value = '';
      try {
        const response = await axios.post('/api/auth/login/', {
          username: username.value,
          password: password.value
        });
        
        if (response.data.status === 'ok') {
          // Trigger a global event or refresh to update App state (since we don't have Vuex/Pinia set up yet)
          // Simple hack: Reload page to force App.vue to re-fetch user info
          window.location.href = '/'; 
        }
      } catch (err) {
        if (err.response && err.response.status === 401) {
          error.value = 'Неверное имя пользователя или пароль';
        } else {
          error.value = 'Ошибка сервера';
          console.error(err);
        }
      } finally {
        loading.value = false;
      }
    };

    return {
      username,
      password,
      error,
      loading,
      handleLogin
    };
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: calc(100vh - 200px);
}

.login-card {
  width: 100%;
  max-width: 400px;
}
</style>
