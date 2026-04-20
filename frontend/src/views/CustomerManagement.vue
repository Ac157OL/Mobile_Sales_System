<template>
  <div class="customer-management">
    <h1>客户管理</h1>
    
    <!-- 搜索和过滤 -->
    <div class="filter-container">
      <el-input
        v-model="searchQuery"
        placeholder="搜索客户名称"
        class="search-input"
        clearable
        @clear="getCustomers"
      />
      <el-button type="primary" @click="getCustomers">搜索</el-button>
      <el-button type="success" @click="showAddDialog">添加客户</el-button>
    </div>

    <!-- 客户数据表格 -->
    <el-table
      v-loading="loading"
      :data="customers"
      border
      style="width: 100%; margin-top: 20px"
      :header-cell-style="{ backgroundColor: '#f5f7fa' }"
    >
      <el-table-column prop="customerID" label="ID" width="80" />
      <el-table-column prop="customerName" label="客户名称" min-width="150" />
      <el-table-column prop="contactPhone" label="联系电话" min-width="150" />
      <el-table-column prop="email" label="电子邮箱" min-width="200" />
      <el-table-column prop="address" label="地址" min-width="250" show-overflow-tooltip />
      <el-table-column prop="registrationDate" label="注册日期" min-width="120" />
      <el-table-column prop="vipLevel" label="VIP等级" width="100">
        <template #default="scope">
          <el-tag :type="getVipTagType(scope.row.vipLevel)">{{ scope.row.vipLevel }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="scope">
          <el-button type="primary" size="small" @click="editCustomer(scope.row)">编辑</el-button>
          <el-button type="danger" size="small" @click="confirmDelete(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-container">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        :total="totalCustomers"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>

    <!-- 添加/编辑客户对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑客户' : '添加客户'"
      width="600px"
      destroy-on-close
    >
      <el-form ref="customerFormRef" :model="customerForm" :rules="customerRules" label-width="100px">
        <el-form-item label="客户名称" prop="customerName">
          <el-input v-model="customerForm.customerName" />
        </el-form-item>
        <el-form-item label="联系电话" prop="contactPhone">
          <el-input v-model="customerForm.contactPhone" />
        </el-form-item>
        <el-form-item label="电子邮箱" prop="email">
          <el-input v-model="customerForm.email" />
        </el-form-item>
        <el-form-item label="地址" prop="address">
          <el-input v-model="customerForm.address" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="VIP等级" prop="vipLevel">
          <el-select v-model="customerForm.vipLevel">
            <el-option label="普通会员" value="普通会员" />
            <el-option label="银卡会员" value="银卡会员" />
            <el-option label="金卡会员" value="金卡会员" />
            <el-option label="钻石会员" value="钻石会员" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitCustomerForm">确认</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

export default {
  name: 'CustomerManagement',
  setup() {
    const loading = ref(false)
    const customers = ref([])
    const totalCustomers = ref(0)
    const currentPage = ref(1)
    const pageSize = ref(10)
    const searchQuery = ref('')
    const dialogVisible = ref(false)
    const isEdit = ref(false)

    const customerForm = reactive({
      customerID: null,
      customerName: '',
      contactPhone: '',
      email: '',
      address: '',
      registrationDate: '',
      vipLevel: '普通会员'
    })

    const customerRules = {
      customerName: [{ required: true, message: '请输入客户名称', trigger: 'blur' }],
      contactPhone: [
        { required: true, message: '请输入联系电话', trigger: 'blur' },
        { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号码格式', trigger: 'blur' }
      ],
      email: [
        { required: true, message: '请输入电子邮箱', trigger: 'blur' },
        { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
      ],
      vipLevel: [{ required: true, message: '请选择VIP等级', trigger: 'change' }]
    }

    const customerFormRef = ref(null)

    // 获取客户列表
    const getCustomers = async () => {
      loading.value = true
      try {
        const params = {
          page: currentPage.value,
          page_size: pageSize.value
        }
        
        if (searchQuery.value) {
          params.search = searchQuery.value
        }
        
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/customers`, { params })
        customers.value = response.data.customers
        totalCustomers.value = response.data.total
      } catch (error) {
        console.error('获取客户列表失败:', error)
        ElMessage.error('获取客户列表失败，请稍后重试')
      } finally {
        loading.value = false
      }
    }

    // 处理分页事件
    const handleSizeChange = (val) => {
      pageSize.value = val
      getCustomers()
    }

    const handleCurrentChange = (val) => {
      currentPage.value = val
      getCustomers()
    }

    // 显示添加客户对话框
    const showAddDialog = () => {
      isEdit.value = false
      Object.keys(customerForm).forEach(key => {
        customerForm[key] = key === 'vipLevel' ? '普通会员' : ''
      })
      dialogVisible.value = true
    }

    // 编辑客户
    const editCustomer = (row) => {
      isEdit.value = true
      Object.keys(customerForm).forEach(key => {
        customerForm[key] = row[key]
      })
      dialogVisible.value = true
    }

    // 提交客户表单
    const submitCustomerForm = async () => {
      if (!customerFormRef.value) return
      
      await customerFormRef.value.validate(async (valid) => {
        if (valid) {
          loading.value = true
          try {
            if (isEdit.value) {
              await axios.put(`${process.env.VUE_APP_API_URL}/api/customers/${customerForm.customerID}`, customerForm)
              ElMessage.success('客户信息更新成功')
            } else {
              await axios.post(`${process.env.VUE_APP_API_URL}/api/customers`, customerForm)
              ElMessage.success('客户添加成功')
            }
            dialogVisible.value = false
            getCustomers()
          } catch (error) {
            console.error('操作失败:', error)
            ElMessage.error(isEdit.value ? '更新客户失败' : '添加客户失败')
          } finally {
            loading.value = false
          }
        }
      })
    }

    // 确认删除
    const confirmDelete = (row) => {
      ElMessageBox.confirm('确定要删除这个客户吗？此操作不可撤销!', '警告', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        loading.value = true
        try {
          await axios.delete(`${process.env.VUE_APP_API_URL}/api/customers/${row.customerID}`)
          ElMessage.success('客户删除成功')
          getCustomers()
        } catch (error) {
          console.error('删除客户失败:', error)
          ElMessage.error('删除客户失败，请稍后重试')
        } finally {
          loading.value = false
        }
      }).catch(() => {
        ElMessage.info('已取消删除')
      })
    }

    // 根据VIP等级返回不同的标签类型
    const getVipTagType = (vipLevel) => {
      switch (vipLevel) {
        case '普通会员': return 'info'
        case '银卡会员': return 'success'
        case '金卡会员': return 'warning'
        case '钻石会员': return 'danger'
        default: return ''
      }
    }

    onMounted(() => {
      getCustomers()
    })

    return {
      loading,
      customers,
      totalCustomers,
      currentPage,
      pageSize,
      searchQuery,
      dialogVisible,
      isEdit,
      customerForm,
      customerFormRef,
      customerRules,
      getCustomers,
      handleSizeChange,
      handleCurrentChange,
      showAddDialog,
      editCustomer,
      submitCustomerForm,
      confirmDelete,
      getVipTagType
    }
  }
}
</script>

<style scoped>
.customer-management {
  padding: 20px;
}

.filter-container {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
}

.search-input {
  width: 300px;
  margin-right: 10px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
