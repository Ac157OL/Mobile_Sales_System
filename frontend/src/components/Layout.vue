<template>
  <div class="layout-container">
    <el-container>
      <!-- 侧边栏 -->
      <el-aside width="200px">
        <el-menu
          :default-active="activeMenu"
          class="sidebar-menu"
          :router="true"
          background-color="#001529"
          text-color="#fff"
          active-text-color="#409EFF">
          <div class="logo-container">
            <h3>手机销售管理系统</h3>
          </div>
          <el-menu-item index="/">
            <el-icon><HomeFilled /></el-icon>
            <span>首页</span>
          </el-menu-item>
          <el-menu-item index="/brands">
            <el-icon><Goods /></el-icon>
            <span>品牌管理</span>
          </el-menu-item>
          <el-menu-item index="/phones">
            <el-icon><Phone /></el-icon>
            <span>手机管理</span>
          </el-menu-item>
          <el-menu-item index="/customers">
            <el-icon><User /></el-icon>
            <span>客户管理</span>
          </el-menu-item>
          <el-menu-item index="/orders">
            <el-icon><List /></el-icon>
            <span>订单管理</span>
          </el-menu-item>
          <el-menu-item index="/statistics">
            <el-icon><DataAnalysis /></el-icon>
            <span>统计分析</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      
      <!-- 主内容区 -->
      <el-container>
        <!-- 头部 -->
        <el-header>
          <div class="header-content">
            <div class="header-title">
              <h2>{{ pageTitle }}</h2>
            </div>
            <div class="user-info">
              <span>欢迎, {{ username }}</span>
              <el-button @click="handleLogout" type="text">退出</el-button>
            </div>
          </div>
        </el-header>
        
        <!-- 内容 -->
        <el-main>
          <slot></slot>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script>
import { computed, ref } from 'vue';
import { useStore } from 'vuex';
import { useRouter, useRoute } from 'vue-router';
import { HomeFilled, Goods, Phone, User, List, DataAnalysis } from '@element-plus/icons-vue';

export default {
  name: 'Layout',
  components: {
    HomeFilled,
    Goods,
    Phone, 
    User,
    List,
    DataAnalysis
  },
  setup() {
    const store = useStore();
    const router = useRouter();
    const route = useRoute();
    
    const username = computed(() => store.getters.user?.username || '用户');
    
    const activeMenu = computed(() => route.path);
    
    const pageTitles = {
      '/': '仪表盘',
      '/brands': '品牌管理',
      '/phones': '手机管理',
      '/customers': '客户管理',
      '/orders': '订单管理',
      '/create-order': '创建订单',
      '/statistics': '统计分析'
    };
    
    const pageTitle = computed(() => {
      return pageTitles[route.path] || (route.path.includes('/orders/') ? '订单详情' : '');
    });
    
    const handleLogout = () => {
      store.dispatch('logout');
      router.push('/login');
    };
    
    return {
      username,
      activeMenu,
      pageTitle,
      handleLogout
    };
  }
};
</script>

<style scoped>
.layout-container {
  height: 100%;
}

.el-container {
  height: 100%;
}

.el-aside {
  background-color: #001529;
  color: white;
  overflow: hidden;
}

.sidebar-menu {
  height: 100%;
  border-right: none;
}

.logo-container {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 14px;
}

.el-header {
  background-color: white;
  color: #333;
  line-height: 60px;
  border-bottom: 1px solid #e6e6e6;
  padding: 0 20px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
}

.user-info span {
  margin-right: 15px;
}

.el-main {
  background-color: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}
</style>
