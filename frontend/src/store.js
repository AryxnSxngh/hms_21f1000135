import { reactive } from 'vue';

// Create a reactive store
export const store = reactive({
  // Initialize state
  isAuthenticated: false,
  auth_token: null,
  role: null,

  // Method to initialize the store from localStorage (page refresh)
  initializeStore() {
    const token = localStorage.getItem('auth_token');
    const role = localStorage.getItem('role');

    if (token && role) {
      this.isAuthenticated = true;
      this.auth_token = token;
      this.role = role;
    }
  },

  // Method to set authentication
  setAuth(token, role) {
    this.isAuthenticated = true;
    this.auth_token = token;
    this.role = role;

    // Store in localStorage to persist login
    localStorage.setItem('auth_token', token);
    localStorage.setItem('role', role);
  },

  // Method to clear authentication (logout)
  clearAuth() {
    this.isAuthenticated = false;
    this.auth_token = null;
    this.role = null;

    localStorage.removeItem('auth_token');
    localStorage.removeItem('role');
  }
});

// Initialize the store when the app loads
store.initializeStore();