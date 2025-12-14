<script setup>
import { ref, onMounted } from 'vue';
import api from '../api';

// Data Refs
const stats = ref({ doctor_count: 0, patient_count: 0, appointment_count: 0 });
const departments = ref([]);
const doctors = ref([]);
const patients = ref([]); // New ref for patients
const appointments = ref([]); // New ref for appointments

// Search Refs
const searchQuery = ref(''); // Doctors search
const searchPatQuery = ref(''); // Patients search
const searchAppQuery = ref(''); // Appointments search

// New Doctor Form Data
const newDeptName = ref('');
const newDeptDesc = ref('');
const docName = ref('');
const docEmail = ref('');
const docPassword = ref('');
const docDeptId = ref('');

const message = ref(null);
const error = ref(null);

// Load data on page load
onMounted(async () => {
  await loadDashboardData();
});

const loadDashboardData = async () => {
  try {
    const [statsRes, deptRes, docsRes, patRes, appRes] = await Promise.all([
      api.get('/admin/stats'),
      api.get('/patient/departments'),
      api.get('/admin/doctors'),
      api.get('/admin/patients'),     // Fetch Patients
      api.get('/admin/appointments')  // Fetch Appointments
    ]);
    
    stats.value = statsRes.data;
    departments.value = deptRes.data;
    doctors.value = docsRes.data;
    patients.value = patRes.data;
    appointments.value = appRes.data;
  } catch (err) {
    console.error(err);
  }
};

// --- Actions ---

const searchDoctors = async () => {
  try {
    const response = await api.get(`/admin/doctors?q=${searchQuery.value}`);
    doctors.value = response.data;
  } catch (err) {
    console.error("Search failed", err);
  }
};

const searchPatients = async () => {
  try {
    const response = await api.get(`/admin/patients?q=${searchPatQuery.value}`);
    patients.value = response.data;
  } catch (err) {
    console.error("Search failed", err);
  }
};

const searchAppointments = async () => {
  try {
    const response = await api.get(`/admin/appointments?q=${searchAppQuery.value}`);
    appointments.value = response.data;
  } catch (err) {
    console.error("Search failed", err);
  }
};

const addDepartment = async () => {
  try {
    await api.post('/admin/departments', {
      name: newDeptName.value,
      description: newDeptDesc.value
    });
    message.value = "Department added successfully!";
    newDeptName.value = '';
    newDeptDesc.value = '';
    loadDashboardData();
  } catch (err) {
    error.value = "Failed to add department.";
  }
};

const addDoctor = async () => {
  try {
    await api.post('/admin/doctors', {
      name: docName.value,
      email: docEmail.value,
      password: docPassword.value,
      department_id: docDeptId.value
    });
    message.value = "Doctor added successfully!";
    docName.value = ''; docEmail.value = ''; docPassword.value = ''; docDeptId.value = '';
    loadDashboardData();
  } catch (err) {
    error.value = err.response?.data?.error || "Failed to add doctor.";
  }
};

const toggleBlacklist = async (doctor) => {
  if (!confirm(`Are you sure you want to blacklist Dr. ${doctor.name}?`)) return;
  
  try {
    await api.post(`/admin/doctors/${doctor.id}/blacklist`);
    message.value = `Dr. ${doctor.name} has been blacklisted.`;
    loadDashboardData();
  } catch (err) {
    error.value = "Action failed.";
  }
};

const unblockDoctor = async (doctor) => {
  if (!confirm(`Are you sure you want to unblock Dr. ${doctor.name}?`)) return;
  
  try {
    await api.post(`/admin/doctors/${doctor.id}/unblock`);
    message.value = `Dr. ${doctor.name} has been unblocked.`;
    loadDashboardData();
  } catch (err) {
    error.value = "Action failed.";
  }
};
</script>

<template>
  <div class="container pb-5">
    <h1 class="mb-4">Admin Dashboard</h1>

    <!-- Alerts -->
    <div v-if="message" class="alert alert-success alert-dismissible fade show">
      {{ message }}
      <button type="button" class="btn-close" @click="message = null"></button>
    </div>
    <div v-if="error" class="alert alert-danger alert-dismissible fade show">
      {{ error }}
      <button type="button" class="btn-close" @click="error = null"></button>
    </div>

    <!-- 1. Statistics Cards -->
    <div class="row mb-4">
      <div class="col-md-4">
        <div class="card text-white bg-primary mb-3">
          <div class="card-body">
            <h5 class="card-title">Total Doctors</h5>
            <p class="card-text fs-2">{{ stats.doctor_count }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card text-white bg-success mb-3">
          <div class="card-body">
            <h5 class="card-title">Total Patients</h5>
            <p class="card-text fs-2">{{ stats.patient_count }}</p>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card text-white bg-info mb-3">
          <div class="card-body">
            <h5 class="card-title">Appointments</h5>
            <p class="card-text fs-2">{{ stats.appointment_count }}</p>
          </div>
        </div>
      </div>
    </div>

    <div class="row">
      <!-- 2. Add Department Form -->
      <div class="col-md-6 mb-4">
        <div class="card h-100 shadow-sm">
          <div class="card-header fw-bold">Add Department</div>
          <div class="card-body">
            <form @submit.prevent="addDepartment">
              <div class="mb-2">
                <label>Name</label>
                <input v-model="newDeptName" class="form-control" required placeholder="e.g. Cardiology">
              </div>
              <div class="mb-2">
                <label>Description</label>
                <input v-model="newDeptDesc" class="form-control" placeholder="Description">
              </div>
              <button class="btn btn-primary mt-2">Create Department</button>
            </form>
          </div>
        </div>
      </div>

      <!-- 3. Add Doctor Form -->
      <div class="col-md-6 mb-4">
        <div class="card h-100 shadow-sm">
          <div class="card-header fw-bold">Add Doctor</div>
          <div class="card-body">
            <form @submit.prevent="addDoctor">
              <div class="row">
                <div class="col-6 mb-2">
                  <label>Name</label>
                  <input v-model="docName" class="form-control" required>
                </div>
                <div class="col-6 mb-2">
                  <label>Department</label>
                  <select v-model="docDeptId" class="form-select" required>
                    <option disabled value="">Select Dept</option>
                    <option v-for="dept in departments" :key="dept.id" :value="dept.id">
                      {{ dept.name }}
                    </option>
                  </select>
                </div>
              </div>
              <div class="mb-2">
                <label>Email (Login)</label>
                <input v-model="docEmail" type="email" class="form-control" required>
              </div>
              <div class="mb-2">
                <label>Password</label>
                <input v-model="docPassword" type="password" class="form-control" required>
              </div>
              <button class="btn btn-success mt-2">Register Doctor</button>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- 4. Manage Doctors List -->
    <div class="card mb-4 shadow-sm">
      <div class="card-header fw-bold">Manage Doctors</div>
      <div class="card-body">
        <div class="input-group mb-3">
          <input 
            v-model="searchQuery" 
            @keyup.enter="searchDoctors" 
            type="text" 
            class="form-control" 
            placeholder="Search doctors by name, email, or department..."
          >
          <button class="btn btn-outline-secondary" type="button" @click="searchDoctors">Search</button>
          <button class="btn btn-outline-secondary" type="button" @click="searchQuery = ''; searchDoctors()">Clear</button>
        </div>

        <table class="table table-hover">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Department</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="doc in doctors" :key="doc.id">
              <td>{{ doc.id }}</td>
              <td>{{ doc.name }}</td>
              <td>{{ doc.department }}</td>
              <td>
                <span :class="doc.status === 'Active' ? 'badge bg-success' : 'badge bg-danger'">
                  {{ doc.status }}
                </span>
              </td>
              <td>
                <button v-if="doc.status === 'Active'" 
                        @click="toggleBlacklist(doc)" 
                        class="btn btn-sm btn-danger">
                  Blacklist
                </button>
                <button v-else 
                        @click="unblockDoctor(doc)" 
                        class="btn btn-sm btn-success">
                  Unblock
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 5. Manage Patients List (New) -->
    <div class="card mb-4 shadow-sm">
      <div class="card-header fw-bold">Manage Patients</div>
      <div class="card-body">
        <div class="input-group mb-3">
          <input 
            v-model="searchPatQuery" 
            @keyup.enter="searchPatients" 
            type="text" 
            class="form-control" 
            placeholder="Search patients by ID or Name..."
          >
          <button class="btn btn-outline-secondary" type="button" @click="searchPatients">Search</button>
          <button class="btn btn-outline-secondary" type="button" @click="searchPatQuery = ''; searchPatients()">Clear</button>
        </div>

        <table class="table table-hover">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Email</th>
              <th>Contact Info</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in patients" :key="p.id">
              <td>{{ p.id }}</td>
              <td>{{ p.name }}</td>
              <td>{{ p.email }}</td>
              <td>{{ p.contact_info }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 6. All Appointments List (New) -->
    <div class="card mb-4 shadow-sm">
      <div class="card-header fw-bold">All Appointments</div>
      <div class="card-body">
        <div class="input-group mb-3">
          <input 
            v-model="searchAppQuery" 
            @keyup.enter="searchAppointments" 
            type="text" 
            class="form-control" 
            placeholder="Search appointments by Patient ID or Name..."
          >
          <button class="btn btn-outline-secondary" type="button" @click="searchAppointments">Search</button>
          <button class="btn btn-outline-secondary" type="button" @click="searchAppQuery = ''; searchAppointments()">Clear</button>
        </div>

        <table class="table table-hover">
          <thead>
            <tr>
              <th>Appt ID</th>
              <th>Date</th>
              <th>Patient (ID)</th>
              <th>Doctor</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="a in appointments" :key="a.id">
              <td>{{ a.id }}</td>
              <td>{{ a.date }} <small class="text-muted">{{ a.time }}</small></td>
              <td>{{ a.patient_name }} (ID: {{ a.patient_id }})</td>
              <td>Dr. {{ a.doctor_name }}</td>
              <td>
                <span :class="{
                  'badge bg-warning text-dark': a.status === 'Booked',
                  'badge bg-success': a.status === 'Completed',
                  'badge bg-secondary': a.status === 'Cancelled'
                }">{{ a.status }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

  </div>
</template>