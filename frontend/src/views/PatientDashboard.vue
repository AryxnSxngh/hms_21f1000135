<script setup>
import { ref, onMounted } from 'vue';
import { RouterLink, useRouter } from 'vue-router'; // Added useRouter
import api from '../api'; 
import { store } from '../store'; 

const router = useRouter(); // Initialize router for navigation
const departments = ref([]);
const appointments = ref([]);
const errorMessage = ref(null);
const successMessage = ref(null);

// Load data when page opens
onMounted(async () => {
  await loadDashboardData();
});

const loadDashboardData = async () => {
  try {
    if (store.role === 'patient') {
      const deptResponse = await api.get('/patient/departments');
      departments.value = deptResponse.data;

      const apptResponse = await api.get('/patient/appointments');
      appointments.value = apptResponse.data;
    }
  } catch (error) {
    errorMessage.value = "Could not load dashboard data.";
    console.error(error);
  }
};

// Filter Helpers
const upcomingAppointments = () => {
  return appointments.value.filter(app => app.status === 'Booked');
};

const pastAppointments = () => {
  return appointments.value.filter(app => app.status === 'Completed' || app.status === 'Cancelled');
};

// Cancel Function
const cancelAppointment = async (appId) => {
  if (!confirm("Are you sure you want to cancel this appointment?")) return;
  
  errorMessage.value = null;
  successMessage.value = null;

  try {
    await api.post(`/patient/appointments/${appId}/cancel`);
    successMessage.value = "Appointment cancelled successfully.";
    loadDashboardData(); // Refresh list
  } catch (err) {
    errorMessage.value = err.response?.data?.error || "Failed to cancel appointment.";
  }
};

// --- NEW: Reschedule Logic ---
const rescheduleAppointment = async (app) => {
  if (!confirm("Rescheduling involves cancelling this appointment and booking a new one. Proceed?")) return;
  
  try {
    // 1. Cancel current appointment
    await api.post(`/patient/appointments/${app.id}/cancel`);
    
    // 2. Redirect to booking page for the same doctor to pick a new slot
    // Note: We use app.doctor_id which needs to be present in the API response
    router.push(`/patient/doctors/${app.doctor_id}/book`);
  } catch (err) {
    errorMessage.value = err.response?.data?.error || "Failed to reschedule. Check cancellation policy.";
  }
};

// Export History Function
const exportHistory = async () => {
  try {
    const response = await api.post('/patient/export');
    alert(response.data.message); 
  } catch (err) {
    console.error(err);
    alert("Failed to start export.");
  }
};
</script>

<template>
  <div>
    <!-- Header with Profile Link -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h1>Patient Dashboard</h1>
      <RouterLink to="/patient/profile" class="btn btn-outline-primary">
        Edit Profile
      </RouterLink>
    </div>
    
    <div class="alert alert-danger" v-if="errorMessage">
      {{ errorMessage }}
    </div>
    <div class="alert alert-success" v-if="successMessage">
      {{ successMessage }}
    </div>

    <div class="row">
      <!-- Left Column: Appointments -->
      <div class="col-md-7">
        
        <!-- Upcoming Appointments Card -->
        <div class="card shadow-sm mb-4">
          <div class="card-header">
            <h3>Your Upcoming Appointments</h3>
          </div>
          <div class="card-body">
            <ul class="list-group list-group-flush">
              <li v-if="upcomingAppointments().length === 0" class="list-group-item">
                You have no upcoming appointments.
              </li>
              
              <li v-for="app in upcomingAppointments()" :key="app.id" class="list-group-item">
                <div class="d-flex justify-content-between align-items-center">
                  <div>
                    <strong>{{ app.date }}</strong> at {{ app.time.substring(0, 5) }}
                    <br>
                    <small>with Dr. {{ app.doctor_name }} ({{ app.department }})</small>
                  </div>
                  <div class="d-flex gap-2">
                    <!-- Reschedule Button -->
                    <button @click="rescheduleAppointment(app)" class="btn btn-outline-warning btn-sm">
                      Reschedule
                    </button>
                    <!-- Cancel Button -->
                    <button @click="cancelAppointment(app.id)" class="btn btn-outline-danger btn-sm">
                      Cancel
                    </button>
                  </div>
                </div>
              </li>
            </ul>
          </div>
        </div>

        <!-- Past Appointments Card -->
        <div class="card shadow-sm mb-4">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h3>Your Past Appointments</h3>
            
            <!-- Export to CSV Button -->
            <button @click="exportHistory" class="btn btn-secondary btn-sm">
              Export to CSV
            </button>
            
          </div>
          <div class="card-body">
            <ul class="list-group list-group-flush">
              <li v-if="pastAppointments().length === 0" class="list-group-item">
                You have no past appointments.
              </li>
              
              <li v-for="app in pastAppointments()" :key="app.id" class="list-group-item">
                <div>
                  <strong>{{ app.date }}</strong> with Dr. {{ app.doctor_name }}
                  <span :class="['badge', app.status === 'Completed' ? 'bg-success' : 'bg-secondary']">{{ app.status }}</span>
                </div>
                <div v-if="app.status === 'Completed' && app.treatment" class="mt-2 p-2 bg-light rounded">
                  <p class="mb-1"><strong>Diagnosis:</strong> {{ app.treatment.diagnosis }}</p>
                  <p class="mb-0"><strong>Prescription:</strong> {{ app.treatment.prescription || 'N/A' }}</p>
                </div>
              </li>
            </ul>
          </div>
        </div>

      </div>

      <!-- Right Column: Book New Appointment -->
      <div class="col-md-5">
        <div class="card shadow-sm">
          <div class="card-header">
            <h3>Book a New Appointment</h3>
          </div>
          <div class="card-body">
            <p>Select a department to see available doctors.</p>
            
            <div class="list-group">
              <li v-if="departments.length === 0" class="list-group-item">
                Loading departments...
              </li>
              
              <RouterLink 
                v-for="dept in departments" 
                :key="dept.id" 
                :to="`/patient/departments/${dept.id}`" 
                class="list-group-item list-group-item-action"
              >
                <strong>{{ dept.name }}</strong>
                <br>
                <small>{{ dept.description }}</small>
              </RouterLink>

            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>