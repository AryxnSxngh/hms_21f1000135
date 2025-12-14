<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import api from '../api'; // Import our new api.js file

// Create "refs" to store the user's input
const name = ref('');
const email = ref('');
const contact = ref('');
const password = ref('');
const errorMessage = ref(null); // To store any error messages

const router = useRouter(); // To redirect the user after success

// This function runs when the form is submitted
const handleRegister = async () => {
  errorMessage.value = null; // Clear any old errors

  try {
    // Send the data to the backend
    await api.post('/register', {
      name: name.value,
      email: email.value,
      contact_info: contact.value,
      password: password.value,
    });

    // If successful, redirect to the login page
    router.push('/login');

  } catch (error) {
    // If an error happens, show it to the user
    errorMessage.value = error.response?.data?.error || 'Registration failed. Please try again.';
  }
};
</script>

<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-8">
        <div class="card shadow">
          <div class="card-header">
            <h3 class="text-center">Patient Registration</h3>
          </div>
          <div class="card-body">
            <form @submit.prevent="handleRegister">
              <div class="mb-3">
                <label for="name" class="form-label">Full Name</label>
                <input type="text" class="form-control" id="name" v-model="name" required />
              </div>

              <div class="mb-3">
                <label for="email" class="form-label">Email address</label>
                <input type="email" class="form-control" id="email" v-model="email" required />
              </div>
              
              <div class="mb-3">
                <label for="contact" class="form-label">Contact Info (Phone)</label>
                <input type="text" class="form-control" id="contact" v-model="contact" required />
              </div>

              <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <input type="password" class="form-control" id="password" v-model="password" required />
              </div>

              <div class="alert alert-danger" v-if="errorMessage">
                {{ errorMessage }}
              </div>
              
              <div class="d-grid">
                <button type="submit" class="btn btn-success">
                  Register
                </button>
              </div>
            </form>

            <div class="mt-3 text-center">
              <span>Already have an account? </span>
              <RouterLink to="/login">Login here</RouterLink>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>