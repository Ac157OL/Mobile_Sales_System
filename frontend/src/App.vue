<template>
  <div class="app-container">
    <router-view v-if="isReady" />
    <div v-else class="loading">
      <el-icon :size="24" class="is-loading">
        <Loading />
      </el-icon>
      <p>加载中...</p>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue';
import { useStore } from 'vuex';
import { useRouter } from 'vue-router';

export default {
  name: 'App',
  setup() {
    const store = useStore();
    const router = useRouter();
    const isReady = ref(false);

    onMounted(async () => {
      // 从本地存储检查token
      const token = localStorage.getItem('token');
      if (token) {
        try {
          // 验证token是否有效
          await store.dispatch('checkAuth');
          // 如果当前在登录页，跳转到首页
          if (router.currentRoute.value.path === '/login') {
            router.push('/');
          }
        } catch (error) {
          // Token无效，清除token
          store.dispatch('logout');
          router.push('/login');
        }
      } else {
        // 没有token，跳转到登录页
        if (router.currentRoute.value.path !== '/login') {
          router.push('/login');
        }
      }
      isReady.value = true;
    });

    return { isReady };
  },
};
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  height: 100%;
  width: 100%;
  font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
}

.app-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.loading {
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}
</style>
