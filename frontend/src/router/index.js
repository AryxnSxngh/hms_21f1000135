import { createRouter, createWebHistory } from 'vue-router'
import { store } from '../store'; // Import our store

// Import our views
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import DoctorDashboard from '../views/DoctorDashboard.vue'
import PatientDashboard from '../views/PatientDashboard.vue'
import DepartmentDoctors from '../views/DepartmentDoctors.vue'
import BookingView from '../views/BookingView.vue'
import PatientProfile from '../views/PatientProfile.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/login'
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView
    },
    // --- NEW DASHBOARD ROUTES ---
    {
      path: '/admin/dashboard',
      name: 'admin-dashboard',
      component: AdminDashboard,
      meta: { requiresAuth: true, role: 'admin' } // Add meta-data
    },
    {
      path: '/doctor/dashboard',
      name: 'doctor-dashboard',
      component: DoctorDashboard,
      meta: { requiresAuth: true, role: 'doctor' }
    },
    {
      path: '/patient/dashboard',
      name: 'patient-dashboard',
      component: PatientDashboard,
      meta: { requiresAuth: true, role: 'patient' }
    },
    {
      path: '/patient/departments/:id', // :id matches any number (1, 2, 3...)
      name: 'department-doctors',
      component: DepartmentDoctors,
      meta: { requiresAuth: true, role: 'patient' }
    },
    {
      path: '/patient/doctors/:id/book',
      name: 'booking',
      component: BookingView,
      meta: { requiresAuth: true, role: 'patient' }
    },
    {
      path: '/patient/profile',
      name: 'patient-profile',
      component: PatientProfile,
      meta: { requiresAuth: true, role: 'patient' }
    }
  ]
})

// --- NEW NAVIGATION GUARD ---
// This function runs BEFORE every navigation
router.beforeEach((to, from, next) => {

  // Check if the route needs authentication
  if (to.meta.requiresAuth) {

    // Check if the user is authenticated
    if (store.isAuthenticated) {

      // Check if the user has the correct role
      if (to.meta.role && store.role !== to.meta.role) {
        // Wrong role, redirect to login
        next('/login');
      } else {
        // Correct role, proceed
        next();
      }
    } else {
      // Not authenticated, redirect to login
      next('/login');
    }
  } else {
    // No auth required, proceed
    next();
  }
});

export default router