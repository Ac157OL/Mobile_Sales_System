<template>
  <div class="login-container">
    <el-card class="login-card">
      <div class="login-header">
        <h2>手机销售管理系统</h2>
      </div>
      <el-form :model="form" :rules="rules" ref="loginForm" label-position="top">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" prefix-icon="el-icon-user"></el-input>
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" prefix-icon="el-icon-lock" show-password></el-input>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleLogin" class="login-button">登录</el-button>
        </el-form-item>
      </el-form>
      <div v-if="error" class="error-message">
        <el-alert :title="error" type="error" show-icon :closable="false"></el-alert>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue';
import { useStore } from 'vuex';
import { useRouter } from 'vue-router';

export default {
  name: 'Login',
  setup() {
    const store = useStore();
    const router = useRouter();
    const loginForm = ref(null);
    
    const form = reactive({
      username: '',
      password: ''
    });
    
    const rules = {
      username: [
        { required: true, message: '请输入用户名', trigger: 'blur' }
      ],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' }
      ]
    };
    
    const loading = computed(() => store.getters.loading);
    const error = computed(() => store.getters.error);
    
    const handleLogin = () => {
      loginForm.value.validate(async valid => {
        if (valid) {
          try {
            await store.dispatch('login', form);
            router.push('/');
          } catch (error) {
            console.error('登录失败:', error);
          }
        }
      });
    };
    
    return {
      form,
      rules,
      loginForm,
      loading,
      error,
      handleLogin
    };
  }
};
</script>

<style scoped>
.login-container {
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f5f7fa;
}

.login-card {
  width: 400px;
  padding: 20px;
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
}

.login-button {
  width: 100%;
}

.error-message {
  margin-top: 20px;
}
</style>
