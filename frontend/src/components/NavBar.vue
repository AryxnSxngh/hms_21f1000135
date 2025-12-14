<script setup>
import { store } from '../store'; // Import our store
import { useRouter } from 'vue-router';

const router = useRouter();

const handleLogout = () => {
  store.clearAuth(); // Clear the token from store/localStorage
  router.push('/login'); // Redirect to login
};
</script>

<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
    <div class="container-fluid">
      <a class="navbar-brand" href="#">Hospital Management System</a>

      <div class="d-flex" v-if="store.isAuthenticated">
        <button class="btn btn-outline-light" @click="handleLogout">
          Logout
        </button>
      </div>
    </div>
  </nav>
</template>