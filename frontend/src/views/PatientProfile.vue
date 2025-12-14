<script setup>
import { ref, onMounted } from 'vue';
import api from '../api';

const profile = ref({ name: '', contact_info: '', email: '' });
const message = ref(null);
const error = ref(null);

onMounted(async () => {
  try {
    const response = await api.get('/patient/profile');
    profile.value = response.data;
  } catch (err) {
    error.value = "Failed to load profile.";
  }
});

const updateProfile = async () => {
  message.value = null;
  error.value = null;
  try {
    await api.put('/patient/profile', {
      name: profile.value.name,
      contact_info: profile.value.contact_info
    });
    message.value = "Profile updated successfully!";
  } catch (err) {
    error.value = "Failed to update profile.";
  }
};
</script>

<template>
  <div class="container mt-5">
    <div class="card shadow">
      <div class="card-header">
        <h3>Edit Profile</h3>
      </div>
      <div class="card-body">
        <div v-if="message" class="alert alert-success">{{ message }}</div>
        <div v-if="error" class="alert alert-danger">{{ error }}</div>

        <form @submit.prevent="updateProfile">
          <div class="mb-3">
            <label class="form-label">Email (Cannot be changed)</label>
            <input v-model="profile.email" type="email" class="form-control" disabled>
          </div>
          <div class="mb-3">
            <label class="form-label">Full Name</label>
            <input v-model="profile.name" type="text" class="form-control" required>
          </div>
          <div class="mb-3">
            <label class="form-label">Contact Info</label>
            <input v-model="profile.contact_info" type="text" class="form-control" required>
          </div>
          <div class="d-flex gap-2">
            <button class="btn btn-primary">Save Changes</button>
            <router-link to="/patient/dashboard" class="btn btn-secondary">Back to Dashboard</router-link>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>