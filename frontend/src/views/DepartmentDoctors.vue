<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, RouterLink } from 'vue-router';
import api from '../api';

// useRoute allows us to get the 'id' from the URL (e.g., /departments/1)
const route = useRoute();
const deptId = route.params.id;

const doctors = ref([]);
const loading = ref(true);
const errorMessage = ref(null);

onMounted(async () => {
  try {
    // Fetch doctors for this specific department ID
    const response = await api.get(`/patient/departments/${deptId}/doctors`);
    doctors.value = response.data;
  } catch (error) {
    errorMessage.value = "Failed to load doctors.";
    console.error(error);
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="container">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2>Select a Doctor</h2>
      <RouterLink to="/patient/dashboard" class="btn btn-secondary">Back to Dashboard</RouterLink>
    </div>
    
    <!-- Loading State -->
    <div v-if="loading" class="text-center">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <!-- Error State -->
    <div v-else-if="errorMessage" class="alert alert-danger">
      {{ errorMessage }}
    </div>

    <!-- Empty State -->
    <div v-else-if="doctors.length === 0" class="alert alert-info">
      No doctors found in this department.
    </div>
    
    <!-- Doctors List -->
    <div class="row" v-else>
      <div class="col-md-4" v-for="doc in doctors" :key="doc.id">
        <div class="card mb-3 shadow-sm">
          <div class="card-body text-center">
            <!-- We use a generic user icon here -->
            <div class="mb-3">
               <svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" fill="currentColor" class="bi bi-person-circle text-secondary" viewBox="0 0 16 16">
                  <path d="M11 6a3 3 0 1 1-6 0 3 3 0 0 1 6 0z"/>
                  <path fill-rule="evenodd" d="M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8zm8-7a7 7 0 0 0-5.468 11.37C3.242 11.226 4.805 10 8 10s4.757 1.225 5.468 2.37A7 7 0 0 0 8 1z"/>
                </svg>
            </div>
            <h5 class="card-title">Dr. {{ doc.name }}</h5>
            <p class="card-text text-muted">Specialist</p>
            
            <!-- Link to the Booking Page (We will build this next) -->
            <RouterLink :to="`/patient/doctors/${doc.id}/book`" class="btn btn-primary w-100">
              View Availability
            </RouterLink>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>