<script setup>
import { RouterView } from 'vue-router';
import NavBar from './components/NavBar.vue'; // Import our new component
</script>

<template>
  <NavBar /> <!-- Add the navbar here -->

  <main class="container mt-4">
    <RouterView /> <!-- The current page will be rendered here -->
  </main>
</template>