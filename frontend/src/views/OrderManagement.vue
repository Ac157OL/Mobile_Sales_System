<template>
  <div class="order-management">
    <h1>订单管理</h1>
    
    <!-- 搜索和过滤 -->
    <div class="filter-container">
      <el-input
        v-model="searchQuery"
        placeholder="搜索订单号/客户名称"
        class="search-input"
        clearable
        @clear="getOrders"
      />
      <el-button type="primary" @click="getOrders">搜索</el-button>
      <el-button type="success" @click="showAddDialog">新增订单</el-button>
    </div>

    <!-- 订单数据表格 -->
    <el-table
      v-loading="loading"
      :data="orders"
      border
      style="width: 100%; margin-top: 20px"
      :header-cell-style="{ backgroundColor: '#f5f7fa' }"
    >
      <el-table-column prop="orderID" label="订单ID" width="90" />
      <el-table-column prop="customerName" label="客户名称" min-width="150" />
      <el-table-column prop="phoneName" label="手机型号" min-width="150" />
      <el-table-column prop="orderDate" label="订单日期" min-width="150" />
      <el-table-column prop="quantity" label="数量" width="80" />
      <el-table-column prop="unitPrice" label="单价(元)" min-width="120">
        <template #default="scope">
          ¥{{ parseFloat(scope.row.unitPrice).toFixed(2) }}
        </template>
      </el-table-column>
      <el-table-column prop="totalAmount" label="总金额(元)" min-width="120">
        <template #default="scope">
          ¥{{ parseFloat(scope.row.totalAmount).toFixed(2) }}
        </template>
      </el-table-column>
      <el-table-column prop="paymentStatus" label="支付状态" width="120">
        <template #default="scope">
          <el-tag :type="getStatusTagType(scope.row.paymentStatus)">
            {{ scope.row.paymentStatus }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="scope">
          <el-button type="primary" size="small" @click="editOrder(scope.row)">编辑</el-button>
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
        :total="totalOrders"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>

    <!-- 添加/编辑订单对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑订单' : '新增订单'"
      width="600px"
      destroy-on-close
    >
      <el-form ref="orderForm" :model="orderForm" :rules="orderRules" label-width="100px">
        <el-form-item label="客户" prop="customerID">
          <el-select v-model="orderForm.customerID" placeholder="选择客户" filterable>
            <el-option
              v-for="customer in customers"
              :key="customer.customerID"
              :label="customer.customerName"
              :value="customer.customerID"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="手机型号" prop="phoneID">
          <el-select v-model="orderForm.phoneID" placeholder="选择手机型号" filterable @change="handlePhoneChange">
            <el-option
              v-for="phone in phones"
              :key="phone.phoneID"
              :label="phone.phoneName"
              :value="phone.phoneID"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="数量" prop="quantity">
          <el-input-number v-model="orderForm.quantity" :min="1" @change="calculateTotal" />
        </el-form-item>
        <el-form-item label="单价(元)" prop="unitPrice">
          <el-input v-model="orderForm.unitPrice" type="number" disabled />
        </el-form-item>
        <el-form-item label="总金额(元)" prop="totalAmount">
          <el-input v-model="orderForm.totalAmount" type="number" disabled />
        </el-form-item>
        <el-form-item label="支付状态" prop="paymentStatus">
          <el-select v-model="orderForm.paymentStatus">
            <el-option label="待支付" value="待支付" />
            <el-option label="已支付" value="已支付" />
            <el-option label="已取消" value="已取消" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitOrderForm">确认</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

export default {
  name: 'OrderManagement',
  setup() {
    const loading = ref(false)
    const orders = ref([])
    const totalOrders = ref(0)
    const currentPage = ref(1)
    const pageSize = ref(10)
    const searchQuery = ref('')
    const dialogVisible = ref(false)
    const isEdit = ref(false)
    const customers = ref([])
    const phones = ref([])
    const orderForm = ref(null)

    const orderFormData = reactive({
      orderID: null,
      customerID: null,
      phoneID: null,
      quantity: 1,
      unitPrice: 0,
      totalAmount: 0,
      paymentStatus: '待支付',
      orderDate: ''
    })

    const orderRules = {
      customerID: [{ required: true, message: '请选择客户', trigger: 'change' }],
      phoneID: [{ required: true, message: '请选择手机型号', trigger: 'change' }],
      quantity: [
        { required: true, message: '请输入数量', trigger: 'blur' },
        { type: 'number', min: 1, message: '数量必须大于0', trigger: 'blur' }
      ],
      paymentStatus: [{ required: true, message: '请选择支付状态', trigger: 'change' }]
    }

    // 获取订单列表
    const getOrders = async () => {
      loading.value = true
      try {
        const params = {
          page: currentPage.value,
          page_size: pageSize.value
        }
        
        if (searchQuery.value) {
          params.search = searchQuery.value
        }
        
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/orders`, { params })
        orders.value = response.data.orders
        totalOrders.value = response.data.total
      } catch (error) {
        console.error('获取订单列表失败:', error)
        ElMessage.error('获取订单列表失败，请稍后重试')
      } finally {
        loading.value = false
      }
    }

    // 获取客户列表和手机列表
    const getCustomersAndPhones = async () => {
      try {
        const [customersResponse, phonesResponse] = await Promise.all([
          axios.get(`${process.env.VUE_APP_API_URL}/api/customers`),
          axios.get(`${process.env.VUE_APP_API_URL}/api/phones`)
        ])
        
        customers.value = customersResponse.data.customers || []
        phones.value = phonesResponse.data.phones || []
      } catch (error) {
        console.error('获取客户或手机列表失败:', error)
        ElMessage.warning('获取参考数据失败，可能影响创建订单')
      }
    }

    // 处理分页事件
    const handleSizeChange = (val) => {
      pageSize.value = val
      getOrders()
    }

    const handleCurrentChange = (val) => {
      currentPage.value = val
      getOrders()
    }

    // 显示添加订单对话框
    const showAddDialog = () => {
      isEdit.value = false
      Object.keys(orderFormData).forEach(key => {
        orderFormData[key] = key === 'quantity' ? 1 : (key === 'paymentStatus' ? '待支付' : (key === 'unitPrice' || key === 'totalAmount' ? 0 : null))
      })
      dialogVisible.value = true
    }

    // 编辑订单
    const editOrder = (row) => {
      isEdit.value = true
      Object.keys(orderFormData).forEach(key => {
        orderFormData[key] = row[key]
      })
      dialogVisible.value = true
    }

    // 当选择手机型号时更新单价并计算总金额
    const handlePhoneChange = () => {
      const selectedPhone = phones.value.find(p => p.phoneID === orderFormData.phoneID)
      if (selectedPhone) {
        orderFormData.unitPrice = selectedPhone.price
        calculateTotal()
      }
    }

    // 计算总金额
    const calculateTotal = () => {
      orderFormData.totalAmount = (orderFormData.unitPrice * orderFormData.quantity).toFixed(2)
    }

    // 提交订单表单
    const submitOrderForm = async () => {
      if (!orderForm.value) return
      
      await orderForm.value.validate(async (valid) => {
        if (valid) {
          loading.value = true
          try {
            if (isEdit.value) {
              await axios.put(`${process.env.VUE_APP_API_URL}/api/orders/${orderFormData.orderID}`, orderFormData)
              ElMessage.success('订单信息更新成功')
            } else {
              await axios.post(`${process.env.VUE_APP_API_URL}/api/orders`, orderFormData)
              ElMessage.success('订单创建成功')
            }
            dialogVisible.value = false
            getOrders()
          } catch (error) {
            console.error('操作失败:', error)
            ElMessage.error(isEdit.value ? '更新订单失败' : '创建订单失败')
          } finally {
            loading.value = false
          }
        }
      })
    }

    // 确认删除
    const confirmDelete = (row) => {
      ElMessageBox.confirm('确定要删除这个订单吗？此操作不可撤销!', '警告', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        loading.value = true
        try {
          await axios.delete(`${process.env.VUE_APP_API_URL}/api/orders/${row.orderID}`)
          ElMessage.success('订单删除成功')
          getOrders()
        } catch (error) {
          console.error('删除订单失败:', error)
          ElMessage.error('删除订单失败，请稍后重试')
        } finally {
          loading.value = false
        }
      }).catch(() => {
        ElMessage.info('已取消删除')
      })
    }

    // 根据支付状态返回不同的标签类型
    const getStatusTagType = (status) => {
      switch (status) {
        case '待支付': return 'warning'
        case '已支付': return 'success'
        case '已取消': return 'danger'
        default: return 'info'
      }
    }

    onMounted(() => {
      getOrders()
      getCustomersAndPhones()
    })

    return {
      loading,
      orders,
      totalOrders,
      currentPage,
      pageSize,
      searchQuery,
      dialogVisible,
      isEdit,
      orderForm: orderForm,
      orderFormData,
      orderRules,
      customers,
      phones,
      getOrders,
      handleSizeChange,
      handleCurrentChange,
      showAddDialog,
      editOrder,
      handlePhoneChange,
      calculateTotal,
      submitOrderForm,
      confirmDelete,
      getStatusTagType
    }
  }
}
</script>

<style scoped>
.order-management {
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
