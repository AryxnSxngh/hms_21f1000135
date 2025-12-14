import 'bootstrap/dist/css/bootstrap.min.css'; // This is the new line
import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import { store } from './store'; // Import the store
import api from './api'; // Import the api

const app = createApp(App);

if (store.isAuthenticated) {
  api.defaults.headers.common['Authentication-Token'] = store.auth_token;
}

app.use(router);
app.mount('#app');