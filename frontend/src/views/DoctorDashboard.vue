<script setup>
import { ref, onMounted } from 'vue';
import api from '../api';
import * as bootstrap from 'bootstrap'; // Import bootstrap for the modal

const appointments = ref([]);
const historyList = ref([]); // Store history data
const selectedPatientName = ref('');
const message = ref(null);
const error = ref(null);

// Form for adding availability
const slotDate = ref('');
const slotStart = ref('');
const slotEnd = ref('');

// Form for completing an appointment
const activeAppointment = ref(null); 
const diagnosis = ref('');
const prescription = ref('');
const notes = ref('');

let historyModal = null; // Reference to the modal

onMounted(async () => {
  await loadAppointments();
  // Initialize the modal (must match ID in template)
  const modalEl = document.getElementById('historyModal');
  if (modalEl) {
    historyModal = new bootstrap.Modal(modalEl);
  }
});

const loadAppointments = async () => {
  try {
    const response = await api.get('/doctor/appointments');
    appointments.value = response.data;
  } catch (err) {
    console.error(err);
  }
};

const addAvailability = async () => {
  try {
    await api.post('/doctor/availability', {
      date: slotDate.value,
      start_time: slotStart.value,
      end_time: slotEnd.value
    });
    message.value = "Availability slot added!";
    slotDate.value = ''; slotStart.value = ''; slotEnd.value = '';
  } catch (err) {
    error.value = "Failed to add slot.";
  }
};

// --- NEW: Cancel Appointment Function ---
const cancelAppointment = async (appId) => {
  if (!confirm("Are you sure you want to cancel this appointment?")) return;
  
  try {
    await api.post(`/doctor/appointments/${appId}/cancel`);
    message.value = "Appointment cancelled successfully.";
    loadAppointments(); // Refresh list
  } catch (err) {
    error.value = err.response?.data?.error || "Failed to cancel appointment.";
  }
};

const openCompleteForm = (appt) => {
  activeAppointment.value = appt;
  diagnosis.value = '';
  prescription.value = '';
  notes.value = '';
};

const submitTreatment = async () => {
  if (!activeAppointment.value) return;

  try {
    await api.post(`/doctor/appointments/${activeAppointment.value.id}/complete`, {
      diagnosis: diagnosis.value,
      prescription: prescription.value,
      notes: notes.value
    });
    message.value = "Appointment completed successfully!";
    activeAppointment.value = null; 
    loadAppointments(); 
  } catch (err) {
    error.value = "Failed to submit treatment.";
  }
};

// --- View History Function ---
const viewPatientHistory = async (patientId, patientName) => {
  selectedPatientName.value = patientName;
  historyList.value = []; // Clear old data
  error.value = null; // Clear any previous errors on the dashboard
  
  try {
    // Show modal immediately
    if (historyModal) historyModal.show();
    
    // Fetch data
    const response = await api.get(`/doctor/patients/${patientId}/history`);
    historyList.value = response.data;
  } catch (err) {
    console.error("Failed to load history", err);
    // Note: We do NOT set error.value here to avoid the red alert on the dashboard
  }
};
</script>

<template>
  <div class="container">
    <h1 class="mb-4">Doctor Dashboard</h1>

    <!-- Alerts -->
    <div v-if="message" class="alert alert-success alert-dismissible fade show">
      {{ message }}
      <button type="button" class="btn-close" @click="message = null"></button>
    </div>
    <div v-if="error" class="alert alert-danger alert-dismissible fade show">
      {{ error }}
      <button type="button" class="btn-close" @click="error = null"></button>
    </div>

    <div class="row">
      <!-- Left Column: Manage Availability -->
      <div class="col-md-4 mb-4">
        <div class="card shadow-sm">
          <div class="card-header bg-info text-white">
            Add Availability Slot
          </div>
          <div class="card-body">
            <form @submit.prevent="addAvailability">
              <div class="mb-3">
                <label class="form-label">Date</label>
                <input v-model="slotDate" type="date" class="form-control" required>
              </div>
              <div class="row mb-3">
                <div class="col-6">
                  <label class="form-label">Start Time</label>
                  <input v-model="slotStart" type="time" class="form-control" required>
                </div>
                <div class="col-6">
                  <label class="form-label">End Time</label>
                  <input v-model="slotEnd" type="time" class="form-control" required>
                </div>
              </div>
              <div class="d-grid">
                <button class="btn btn-primary">Add Slot</button>
              </div>
            </form>
          </div>
        </div>
      </div>

      <!-- Right Column: Appointments -->
      <div class="col-md-8">
        
        <!-- Treatment Form -->
        <div v-if="activeAppointment" class="card mb-4 border-primary">
          <div class="card-header bg-primary text-white d-flex justify-content-between">
            <span>Complete Appointment for {{ activeAppointment.patient_name }}</span>
            <button @click="activeAppointment = null" class="btn btn-sm btn-close btn-white"></button>
          </div>
          <div class="card-body">
            <form @submit.prevent="submitTreatment">
              <div class="mb-2">
                <label>Diagnosis</label>
                <textarea v-model="diagnosis" class="form-control" required></textarea>
              </div>
              <div class="mb-2">
                <label>Prescription</label>
                <textarea v-model="prescription" class="form-control"></textarea>
              </div>
              <div class="mb-2">
                <label>Notes</label>
                <input v-model="notes" class="form-control">
              </div>
              <button class="btn btn-success">Submit Record</button>
            </form>
          </div>
        </div>

        <!-- Appointments List -->
        <div class="card shadow-sm">
          <div class="card-header">
            Upcoming Appointments
          </div>
          <div class="card-body">
            <div v-if="appointments.length === 0" class="alert alert-light">
              No upcoming appointments found.
            </div>
            
            <ul v-else class="list-group list-group-flush">
              <li v-for="app in appointments" :key="app.id" class="list-group-item">
                <div class="d-flex justify-content-between align-items-center">
                  <div>
                    <h5>{{ app.patient_name }}</h5>
                    <p class="mb-0 text-muted">
                      {{ app.date }} at {{ app.time }}
                    </p>
                  </div>
                  <!-- Buttons Group -->
                  <div class="d-flex gap-2">
                     <!-- View History Button -->
                     <button @click="viewPatientHistory(app.patient_id, app.patient_name)" class="btn btn-outline-secondary btn-sm">
                        View History
                     </button>
                     <!-- Mark Complete Button -->
                     <button v-if="!activeAppointment" @click="openCompleteForm(app)" class="btn btn-outline-success btn-sm">
                        Mark Complete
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

      </div>
    </div>

    <!-- History Modal -->
    <div class="modal fade" id="historyModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">History: {{ selectedPatientName }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div v-if="historyList.length === 0" class="text-center text-muted">
              No previous history found for this patient.
            </div>
            <table v-else class="table table-striped">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Doctor</th>
                  <th>Diagnosis</th>
                  <th>Prescription</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="rec in historyList" :key="rec.appointment_id">
                  <td>{{ rec.date }}</td>
                  <td>{{ rec.doctor_name }}</td>
                  <td>{{ rec.diagnosis }}</td>
                  <td>{{ rec.prescription }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>