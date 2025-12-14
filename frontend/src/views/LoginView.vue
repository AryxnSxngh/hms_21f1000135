<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import api from '../api';        // Import our api.js
import { store } from '../store'; // Import our new store

// Create refs for form data
const email = ref('');
const password = ref('');
const errorMessage = ref(null);

const router = useRouter(); // To redirect the user

// This function runs when the form is submitted
const handleLogin = async () => {
  errorMessage.value = null;

  try {
    // 1. Send login request
    const response = await api.post('/login', {
      email: email.value,
      password: password.value,
    });

    // 2. Get data from response
    const { auth_token, role } = response.data;

    // 3. Save data to our store
    store.setAuth(auth_token, role);
    
    // 4. Set the token for all future API requests
    api.defaults.headers.common['Authentication-Token'] = auth_token;

    // 5. Redirect based on role
    if (role === 'admin') {
      router.push('/admin/dashboard');
    } else if (role === 'doctor') {
      router.push('/doctor/dashboard');
    } else if (role === 'patient') {
      router.push('/patient/dashboard');
    }

  } catch (error) {
    errorMessage.value = error.response?.data?.error || 'Login failed.';
  }
};
</script>

<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6">
        <div class="card shadow">
          <div class="card-header">
            <h3 class="text-center">Login</h3>
          </div>
          <div class="card-body">
            <!-- Call handleLogin on submit -->
            <form @submit.prevent="handleLogin">
              <!-- Email -->
              <div class="mb-3">
                <label for="email" class="form-label">Email address</label>
                <!-- Use v-model to link to refs -->
                <input type="email" class="form-control" id="email" v-model="email" required />
              </div>
              
              <!-- Password -->
              <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <input type="password" class="form-control" id="password" v-model="password" required />
              </div>

              <!-- Error Message -->
              <div class="alert alert-danger" v-if="errorMessage">
                {{ errorMessage }}
              </div>
              
              <!-- Login Button -->
              <div class="d-grid">
                <button type="submit" class="btn btn-primary">
                  Login
                </button>
              </div>
            </form>

            <!-- Link to Register -->
            <div class="mt-3 text-center">
              <span>Don't have an account? </span>
              <!-- Use RouterLink -->
              <RouterLink to="/register">Register here</RouterLink>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>