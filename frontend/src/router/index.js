import { createRouter, createWebHistory } from 'vue-router';

// 页面组件
import Login from '../views/Login.vue';
import Dashboard from '../views/Dashboard.vue';
import BrandManagement from '../views/BrandManagement.vue';
import PhoneManagement from '../views/PhoneManagement.vue';
import CustomerManagement from '../views/CustomerManagement.vue';
import OrderManagement from '../views/OrderManagement.vue';
import OrderDetail from '../views/OrderDetail.vue';
import CreateOrder from '../views/CreateOrder.vue';
import Statistics from '../views/Statistics.vue';

const routes = [
    {
        path: '/login',
        name: 'Login',
        component: Login,
        meta: { requiresAuth: false }
    },
    {
        path: '/',
        name: 'Dashboard',
        component: Dashboard,
        meta: { requiresAuth: true }
    },
    {
        path: '/brands',
        name: 'BrandManagement',
        component: BrandManagement,
        meta: { requiresAuth: true }
    },
    {
        path: '/phones',
        name: 'PhoneManagement',
        component: PhoneManagement,
        meta: { requiresAuth: true }
    },
    {
        path: '/customers',
        name: 'CustomerManagement',
        component: CustomerManagement,
        meta: { requiresAuth: true }
    },
    {
        path: '/orders',
        name: 'OrderManagement',
        component: OrderManagement,
        meta: { requiresAuth: true }
    },
    {
        path: '/orders/:id',
        name: 'OrderDetail',
        component: OrderDetail,
        meta: { requiresAuth: true }
    },
    {
        path: '/create-order',
        name: 'CreateOrder',
        component: CreateOrder,
        meta: { requiresAuth: true }
    },
    {
        path: '/statistics',
        name: 'Statistics',
        component: Statistics,
        meta: { requiresAuth: true }
    }
];

const router = createRouter({
    history: createWebHistory(process.env.BASE_URL),
    routes
});

// 导航守卫
router.beforeEach((to, from, next) => {
    const requiresAuth = to.matched.some(record => record.meta.requiresAuth);
    const isLoggedIn = localStorage.getItem('token');

    if (requiresAuth && !isLoggedIn) {
        next('/login');
    } else if (to.path === '/login' && isLoggedIn) {
        next('/');
    } else {
        next();
    }
});

export default router;
