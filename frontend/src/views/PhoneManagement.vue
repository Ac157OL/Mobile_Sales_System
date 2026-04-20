<template>
  <Layout>
    <div class="phone-management-container">
      <el-card class="box-card">
        <template #header>
          <div class="card-header">
            <div class="header-left">
              <h3>手机管理</h3>
              <el-select v-model="filterBrandId" placeholder="品牌筛选" clearable @change="handleBrandFilter">
                <el-option
                  v-for="brand in brands"
                  :key="brand.brandId"
                  :label="brand.brandName"
                  :value="brand.brandId"
                />
              </el-select>
            </div>
            <el-button type="primary" @click="handleAddClick">添加手机</el-button>
          </div>
        </template>
        
        <el-table :data="displayPhones" style="width: 100%" v-loading="loading">
          <el-table-column prop="phoneId" label="ID" width="80" />
          <el-table-column prop="model" label="型号" />
          <el-table-column prop="brandName" label="品牌" />
          <el-table-column prop="price" label="价格">
            <template #default="scope">
              ¥{{ scope.row.price.toFixed(2) }}
            </template>
          </el-table-column>
          <el-table-column prop="launchDate" label="上市日期" />
          <el-table-column fixed="right" label="操作" width="150">
            <template #default="scope">
              <el-button @click="handleEdit(scope.row)" type="primary" size="small" text>编辑</el-button>
              <el-popconfirm
                title="确认删除该手机吗？"
                @confirm="handleDelete(scope.row.phoneId)"
                width="220"
              >
                <template #reference>
                  <el-button type="danger" size="small" text>删除</el-button>
                </template>
              </el-popconfirm>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
      
      <!-- 手机表单对话框 -->
      <el-dialog
        v-model="dialogVisible"
        :title="formMode === 'add' ? '添加手机' : '编辑手机'"
        width="500px"
      >
        <el-form :model="form" :rules="rules" ref="phoneForm" label-width="100px">
          <el-form-item label="型号" prop="model">
            <el-input v-model="form.model" placeholder="请输入手机型号" />
          </el-form-item>
          <el-form-item label="品牌" prop="brandId">
            <el-select v-model="form.brandId" placeholder="请选择品牌">
              <el-option
                v-for="brand in brands"
                :key="brand.brandId"
                :label="brand.brandName"
                :value="brand.brandId"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="价格" prop="price">
            <el-input-number v-model="form.price" :min="0" :precision="2" :step="100" />
          </el-form-item>
          <el-form-item label="上市日期" prop="launchDate">
            <el-date-picker
              v-model="form.launchDate"
              type="date"
              placeholder="选择上市日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
            />
          </el-form-item>
        </el-form>
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="dialogVisible = false">取消</el-button>
            <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确认</el-button>
          </span>
        </template>
      </el-dialog>
    </div>
  </Layout>
</template>

<script>
import { ref, reactive, onMounted, computed, watch } from 'vue';
import { useStore } from 'vuex';
import { useRoute } from 'vue-router';
import Layout from '../components/Layout.vue';
import { ElMessage } from 'element-plus';

export default {
  name: 'PhoneManagement',
  components: {
    Layout
  },
  setup() {
    const store = useStore();
    const route = useRoute();
    const phoneForm = ref(null);
    
    const phones = computed(() => store.state.phones);
    const brands = computed(() => store.state.brands);
    const loading = computed(() => store.state.loading);
    
    const filterBrandId = ref(null);
    const displayPhones = computed(() => {
      if (!filterBrandId.value) return phones.value;
      return phones.value.filter(phone => phone.brandId === filterBrandId.value);
    });
    
    const dialogVisible = ref(false);
    const submitLoading = ref(false);
    const formMode = ref('add'); // 'add' 或 'edit'
    
    const form = reactive({
      phoneId: null,
      model: '',
      brandId: null,
      price: 0,
      launchDate: ''
    });
    
    const rules = {
      model: [
        { required: true, message: '请输入手机型号', trigger: 'blur' },
        { min: 1, max: 100, message: '长度在1到100个字符之间', trigger: 'blur' }
      ],
      brandId: [
        { required: true, message: '请选择品牌', trigger: 'change' }
      ],
      price: [
        { required: true, message: '请输入价格', trigger: 'change' },
        { type: 'number', min: 0, message: '价格必须大于等于0', trigger: 'change' }
      ],
      launchDate: [
        { required: true, message: '请选择上市日期', trigger: 'change' }
      ]
    };
    
    const resetForm = () => {
      form.phoneId = null;
      form.model = '';
      form.brandId = null;
      form.price = 0;
      form.launchDate = '';
      
      if (phoneForm.value) {
        phoneForm.value.resetFields();
      }
    };
    
    const handleAddClick = () => {
      formMode.value = 'add';
      resetForm();
      dialogVisible.value = true;
    };
    
    const handleEdit = (phone) => {
      formMode.value = 'edit';
      form.phoneId = phone.phoneId;
      form.model = phone.model;
      form.brandId = phone.brandId;
      form.price = phone.price;
      form.launchDate = phone.launchDate;
      
      dialogVisible.value = true;
    };
    
    const handleSubmit = () => {
      phoneForm.value.validate(async valid => {
        if (valid) {
          submitLoading.value = true;
          
          try {
            if (formMode.value === 'add') {
              await store.dispatch('createPhone', {
                model: form.model,
                brandId: form.brandId,
                price: form.price,
                launchDate: form.launchDate
              });
              ElMessage.success('手机添加成功');
            } else {
              await store.dispatch('updatePhone', {
                phoneId: form.phoneId,
                phoneData: {
                  model: form.model,
                  brandId: form.brandId,
                  price: form.price,
                  launchDate: form.launchDate
                }
              });
              ElMessage.success('手机更新成功');
            }
            
            dialogVisible.value = false;
          } catch (error) {
            console.error('操作失败:', error);
            ElMessage.error(`操作失败: ${error.response?.data?.message || '未知错误'}`);
          } finally {
            submitLoading.value = false;
          }
        }
      });
    };
    
    const handleDelete = async (phoneId) => {
      try {
        await store.dispatch('deletePhone', phoneId);
        ElMessage.success('手机删除成功');
      } catch (error) {
        console.error('删除失败:', error);
        ElMessage.error(`删除失败: ${error.response?.data?.message || '未知错误'}`);
      }
    };
    
    const handleBrandFilter = (value) => {
      filterBrandId.value = value || null;
    };
    
    onMounted(async () => {
      try {
        // 检查URL中是否有brandId参数
        const urlBrandId = route.query.brandId;
        if (urlBrandId) {
          filterBrandId.value = parseInt(urlBrandId);
        }
        
        // 加载品牌和手机数据
        await Promise.all([
          store.dispatch('fetchBrands'),
          store.dispatch('fetchPhones')
        ]);
      } catch (error) {
        console.error('获取数据失败:', error);
        ElMessage.error('获取数据失败');
      }
    });
    
    return {
      phones,
      brands,
      loading,
      displayPhones,
      filterBrandId,
      dialogVisible,
      submitLoading,
      formMode,
      form,
      rules,
      phoneForm,
      handleAddClick,
      handleEdit,
      handleSubmit,
      handleDelete,
      handleBrandFilter
    };
  }
};
</script>

<style scoped>
.phone-management-container {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
}
</style>
