import { createStore } from 'vuex';
import axios from 'axios';

export default createStore({
    state: {
        user: null,
        isAuthenticated: false,
        brands: [],
        phones: [],
        customers: [],
        orders: [],
        currentBrand: null,
        currentPhone: null,
        currentCustomer: null,
        currentOrder: null,
        dashboardStats: null,
        loading: false,
        error: null
    },

    getters: {
        isAuthenticated: state => state.isAuthenticated,
        user: state => state.user,
        brands: state => state.brands,
        phones: state => state.phones,
        customers: state => state.customers,
        orders: state => state.orders,
        currentBrand: state => state.currentBrand,
        currentPhone: state => state.currentPhone,
        currentCustomer: state => state.currentCustomer,
        currentOrder: state => state.currentOrder,
        dashboardStats: state => state.dashboardStats,
        loading: state => state.loading,
        error: state => state.error
    },

    mutations: {
        SET_USER(state, user) {
            state.user = user;
            state.isAuthenticated = !!user;
        },
        SET_BRANDS(state, brands) {
            state.brands = brands;
        },
        SET_CURRENT_BRAND(state, brand) {
            state.currentBrand = brand;
        },
        SET_PHONES(state, phones) {
            state.phones = phones;
        },
        SET_CURRENT_PHONE(state, phone) {
            state.currentPhone = phone;
        },
        SET_CUSTOMERS(state, customers) {
            state.customers = customers;
        },
        SET_CURRENT_CUSTOMER(state, customer) {
            state.currentCustomer = customer;
        },
        SET_ORDERS(state, orders) {
            state.orders = orders;
        },
        SET_CURRENT_ORDER(state, order) {
            state.currentOrder = order;
        },
        SET_DASHBOARD_STATS(state, stats) {
            state.dashboardStats = stats;
        },
        SET_LOADING(state, loading) {
            state.loading = loading;
        },
        SET_ERROR(state, error) {
            state.error = error;
        },
        CLEAR_ERROR(state) {
            state.error = null;
        }
    },

    actions: {
        // 认证相关
        async login({ commit }, credentials) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.post('/api/login', credentials);
                const { access_token, username } = response.data;
                localStorage.setItem('token', access_token);
                commit('SET_USER', { username });
                commit('CLEAR_ERROR');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '登录失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async checkAuth({ commit }) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get('/api/check-auth');
                if (response.data.authenticated) {
                    commit('SET_USER', { username: response.data.username });
                }
                return response;
            } catch (error) {
                commit('SET_USER', null);
                localStorage.removeItem('token');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        logout({ commit }) {
            localStorage.removeItem('token');
            commit('SET_USER', null);
        },

        // 品牌管理
        async fetchBrands({ commit }) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get('/api/brands');
                commit('SET_BRANDS', response.data);
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '获取品牌列表失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async fetchBrand({ commit }, brandId) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get(`/api/brands/${brandId}`);
                commit('SET_CURRENT_BRAND', response.data);
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '获取品牌详情失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async createBrand({ commit, dispatch }, brandData) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.post('/api/brands', brandData);
                await dispatch('fetchBrands');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '创建品牌失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async updateBrand({ commit, dispatch }, { brandId, brandData }) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.put(`/api/brands/${brandId}`, brandData);
                await dispatch('fetchBrands');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '更新品牌失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async deleteBrand({ commit, dispatch }, brandId) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.delete(`/api/brands/${brandId}`);
                await dispatch('fetchBrands');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '删除品牌失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        // 手机管理
        async fetchPhones({ commit }) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get('/api/phones');
                commit('SET_PHONES', response.data);
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '获取手机列表失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async fetchPhone({ commit }, phoneId) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get(`/api/phones/${phoneId}`);
                commit('SET_CURRENT_PHONE', response.data);
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '获取手机详情失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async createPhone({ commit, dispatch }, phoneData) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.post('/api/phones', phoneData);
                await dispatch('fetchPhones');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '创建手机失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async updatePhone({ commit, dispatch }, { phoneId, phoneData }) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.put(`/api/phones/${phoneId}`, phoneData);
                await dispatch('fetchPhones');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '更新手机失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async deletePhone({ commit, dispatch }, phoneId) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.delete(`/api/phones/${phoneId}`);
                await dispatch('fetchPhones');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '删除手机失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        // 客户管理
        async fetchCustomers({ commit }) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get('/api/customers');
                commit('SET_CUSTOMERS', response.data);
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '获取客户列表失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async fetchCustomer({ commit }, customerId) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get(`/api/customers/${customerId}`);
                commit('SET_CURRENT_CUSTOMER', response.data);
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '获取客户详情失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async createCustomer({ commit, dispatch }, customerData) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.post('/api/customers', customerData);
                await dispatch('fetchCustomers');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '创建客户失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async updateCustomer({ commit, dispatch }, { customerId, customerData }) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.put(`/api/customers/${customerId}`, customerData);
                await dispatch('fetchCustomers');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '更新客户失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async deleteCustomer({ commit, dispatch }, customerId) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.delete(`/api/customers/${customerId}`);
                await dispatch('fetchCustomers');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '删除客户失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        // 订单管理
        async fetchOrders({ commit }) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get('/api/orders');
                commit('SET_ORDERS', response.data);
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '获取订单列表失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async fetchOrder({ commit }, orderId) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get(`/api/orders/${orderId}`);
                commit('SET_CURRENT_ORDER', response.data);
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '获取订单详情失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async createOrder({ commit, dispatch }, orderData) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.post('/api/orders', orderData);
                await dispatch('fetchOrders');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '创建订单失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        async deleteOrder({ commit, dispatch }, orderId) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.delete(`/api/orders/${orderId}`);
                await dispatch('fetchOrders');
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '删除订单失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        },

        // 仪表盘
        async fetchDashboardStats({ commit }) {
            commit('SET_LOADING', true);
            try {
                const response = await axios.get('/api/stats/dashboard');
                commit('SET_DASHBOARD_STATS', response.data);
                return response;
            } catch (error) {
                commit('SET_ERROR', error.response?.data?.message || '获取仪表盘数据失败');
                throw error;
            } finally {
                commit('SET_LOADING', false);
            }
        }
    }
});
