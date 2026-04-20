<template>
  <Layout>
    <div class="brand-management-container">
      <el-card class="box-card">
        <template #header>
          <div class="card-header">
            <h3>品牌管理</h3>
            <el-button type="primary" @click="handleAddClick">添加品牌</el-button>
          </div>
        </template>
        
        <el-table :data="brands" style="width: 100%" v-loading="loading">
          <el-table-column prop="brandId" label="ID" width="80" />
          <el-table-column prop="brandName" label="品牌名称" />
          <el-table-column prop="manufacturer" label="制造商" />
          <el-table-column prop="foundingYear" label="成立年份" />
          <el-table-column label="知名品牌" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.isFamous ? 'success' : 'info'">
                {{ scope.row.isFamous ? '是' : '否' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column fixed="right" label="操作" width="180">
            <template #default="scope">
              <el-button @click="handleEdit(scope.row)" type="primary" size="small" text>编辑</el-button>
              <el-popconfirm
                title="确认删除该品牌吗？"
                @confirm="handleDelete(scope.row.brandId)"
                width="220"
              >
                <template #reference>
                  <el-button type="danger" size="small" text>删除</el-button>
                </template>
              </el-popconfirm>
              <el-button @click="viewPhones(scope.row.brandId)" type="info" size="small" text>查看手机</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
      
      <!-- 品牌表单对话框 -->
      <el-dialog
        v-model="dialogVisible"
        :title="formMode === 'add' ? '添加品牌' : '编辑品牌'"
        width="500px"
      >
        <el-form :model="form" :rules="rules" ref="brandForm" label-width="100px">
          <el-form-item label="品牌名称" prop="brandName">
            <el-input v-model="form.brandName" placeholder="请输入品牌名称" />
          </el-form-item>
          <el-form-item label="制造商" prop="manufacturer">
            <el-input v-model="form.manufacturer" placeholder="请输入制造商名称" />
          </el-form-item>
          <el-form-item label="成立年份" prop="foundingYear">
            <el-input-number v-model="form.foundingYear" :min="1800" :max="2100" />
          </el-form-item>
          <el-form-item label="知名品牌">
            <el-switch v-model="form.isFamous" />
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
import { ref, reactive, onMounted, computed } from 'vue';
import { useStore } from 'vuex';
import { useRouter } from 'vue-router';
import Layout from '../components/Layout.vue';
import { ElMessage } from 'element-plus';

export default {
  name: 'BrandManagement',
  components: {
    Layout
  },
  setup() {
    const store = useStore();
    const router = useRouter();
    const brandForm = ref(null);
    
    const brands = computed(() => store.state.brands);
    const loading = computed(() => store.state.loading);
    
    const dialogVisible = ref(false);
    const submitLoading = ref(false);
    const formMode = ref('add'); // 'add' 或 'edit'
    
    const form = reactive({
      brandId: null,
      brandName: '',
      manufacturer: '',
      foundingYear: new Date().getFullYear(),
      isFamous: false
    });
    
    const rules = {
      brandName: [
        { required: true, message: '请输入品牌名称', trigger: 'blur' },
        { min: 1, max: 100, message: '长度在1到100个字符之间', trigger: 'blur' }
      ],
      manufacturer: [
        { required: true, message: '请输入制造商名称', trigger: 'blur' },
        { min: 1, max: 100, message: '长度在1到100个字符之间', trigger: 'blur' }
      ],
      foundingYear: [
        { required: true, message: '请输入成立年份', trigger: 'change' },
        { type: 'number', message: '成立年份必须是数字', trigger: 'change' }
      ]
    };
    
    const resetForm = () => {
      form.brandId = null;
      form.brandName = '';
      form.manufacturer = '';
      form.foundingYear = new Date().getFullYear();
      form.isFamous = false;
      
      if (brandForm.value) {
        brandForm.value.resetFields();
      }
    };
    
    const handleAddClick = () => {
      formMode.value = 'add';
      resetForm();
      dialogVisible.value = true;
    };
    
    const handleEdit = (brand) => {
      formMode.value = 'edit';
      form.brandId = brand.brandId;
      form.brandName = brand.brandName;
      form.manufacturer = brand.manufacturer;
      form.foundingYear = brand.foundingYear;
      form.isFamous = brand.isFamous;
      
      dialogVisible.value = true;
    };
    
    const handleSubmit = () => {
      brandForm.value.validate(async valid => {
        if (valid) {
          submitLoading.value = true;
          
          try {
            if (formMode.value === 'add') {
              await store.dispatch('createBrand', {
                brandName: form.brandName,
                manufacturer: form.manufacturer,
                foundingYear: form.foundingYear,
                isFamous: form.isFamous
              });
              ElMessage.success('品牌添加成功');
            } else {
              await store.dispatch('updateBrand', {
                brandId: form.brandId,
                brandData: {
                  brandName: form.brandName,
                  manufacturer: form.manufacturer,
                  foundingYear: form.foundingYear,
                  isFamous: form.isFamous
                }
              });
              ElMessage.success('品牌更新成功');
            }
            
            dialogVisible.value = false;
          } catch (error) {
            console.error('操作失败:', error);
            ElMessage.error(`操作失败: ${error.message || '未知错误'}`);
          } finally {
            submitLoading.value = false;
          }
        }
      });
    };
    
    const handleDelete = async (brandId) => {
      try {
        await store.dispatch('deleteBrand', brandId);
        ElMessage.success('品牌删除成功');
      } catch (error) {
        console.error('删除失败:', error);
        ElMessage.error(`删除失败: ${error.response?.data?.message || '未知错误'}`);
      }
    };
    
    const viewPhones = (brandId) => {
      router.push({
        path: '/phones',
        query: { brandId }
      });
    };
    
    onMounted(async () => {
      try {
        await store.dispatch('fetchBrands');
      } catch (error) {
        console.error('获取品牌列表失败:', error);
        ElMessage.error('获取品牌列表失败');
      }
    });
    
    return {
      brands,
      loading,
      dialogVisible,
      submitLoading,
      formMode,
      form,
      rules,
      brandForm,
      handleAddClick,
      handleEdit,
      handleSubmit,
      handleDelete,
      viewPhones
    };
  }
};
</script>

<style scoped>
.brand-management-container {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
}
</style>
