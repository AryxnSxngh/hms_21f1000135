<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter, RouterLink } from 'vue-router';
import api from '../api';

const route = useRoute();
const router = useRouter();
const doctorId = route.params.id; // Get doctor ID from URL

const slots = ref([]);
const loading = ref(true);
const errorMessage = ref(null);
const successMessage = ref(null);

// Fetch available slots when page loads
onMounted(async () => {
  try {
    const response = await api.get(`/patient/doctors/${doctorId}/availability`);
    slots.value = response.data;
  } catch (error) {
    errorMessage.value = "Failed to load availability.";
    console.error(error);
  } finally {
    loading.value = false;
  }
});

// Function to handle the booking
const bookSlot = async (slotId) => {
  if (!confirm("Are you sure you want to book this appointment?")) return;

  try {
    await api.post('/patient/appointments/book', {
      slot_id: slotId
    });
    
    successMessage.value = "Appointment booked successfully! Redirecting...";
    
    // Wait 2 seconds then go back to dashboard
    setTimeout(() => {
      router.push('/patient/dashboard');
    }, 2000);

  } catch (error) {
    errorMessage.value = error.response?.data?.error || "Booking failed.";
  }
};
</script>

<template>
  <div class="container">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2>Book Appointment</h2>
      <RouterLink to="/patient/dashboard" class="btn btn-secondary">Cancel</RouterLink>
    </div>

    <!-- Messages -->
    <div v-if="successMessage" class="alert alert-success">
      {{ successMessage }}
    </div>
    <div v-if="errorMessage" class="alert alert-danger">
      {{ errorMessage }}
    </div>
    
    <!-- Loading -->
    <div v-if="loading" class="text-center">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else-if="slots.length === 0" class="alert alert-warning">
      No available slots found for this doctor.
    </div>

    <!-- Slots List -->
    <div v-else class="row">
      <div class="col-md-4" v-for="slot in slots" :key="slot.slot_id">
        <div class="card mb-3 border-primary">
          <div class="card-body text-center">
            <h5 class="card-title text-primary">{{ slot.date }}</h5>
            <p class="card-text fs-4 fw-bold">
              {{ slot.start_time }} - {{ slot.end_time }}
            </p>
            <button @click="bookSlot(slot.slot_id)" class="btn btn-success w-100">
              Book Now
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>