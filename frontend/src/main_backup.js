// 这是一个基础版的main.js，用于确保项目可以启动
// 如果已经有更完整版本，请保留那些版本
import { createApp } from 'vue';
import ElementPlus from 'element-plus';
import 'element-plus/dist/index.css';
import App from './App.vue';

// 尝试导入可能已存在的router和store
let router, store;
try {
    router = require('./router').default;
} catch (e) {
    console.warn('Router not found or incomplete. Basic navigation only.');
}

try {
    store = require('./store').default;
} catch (e) {
    console.warn('Store not found or incomplete. App will have limited functionality.');
}

// 创建Vue应用
const app = createApp(App);

// 使用Element Plus
app.use(ElementPlus);

// 添加router和store（如果存在）
if (router) app.use(router);
if (store) app.use(store);

// 挂载应用
app.mount('#app');
