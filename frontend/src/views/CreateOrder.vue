<template>
  <div class="create-order">
    <div class="page-header">
      <h1>{{ isEdit ? '编辑订单' : '创建新订单' }}</h1>
      <div class="header-actions">
        <el-button @click="$router.push('/orders')">返回订单列表</el-button>
      </div>
    </div>
    
    <el-form
      ref="orderForm"
      :model="orderData"
      :rules="orderRules"
      label-width="120px"
      class="order-form"
    >
      <el-card class="form-card">
        <template #header>
          <div class="card-header">客户信息</div>
        </template>
        
        <el-form-item label="选择客户" prop="customerID">
          <el-select 
            v-model="orderData.customerID"
            placeholder="请选择客户" 
            filterable
            style="width: 100%"
          >
            <el-option
              v-for="customer in customers"
              :key="customer.customerID"
              :label="customer.customerName"
              :value="customer.customerID"
            >
              <div style="display: flex; justify-content: space-between">
                <span>{{ customer.customerName }}</span>
                <span style="color: #8492a6; font-size: 0.9em">
                  {{ customer.contactPhone || '无联系电话' }}
                </span>
              </div>
            </el-option>
          </el-select>
        </el-form-item>
        
        <div v-if="selectedCustomer" class="customer-info">
          <div class="info-item">
            <span class="info-label">联系电话：</span>
            <span>{{ selectedCustomer.contactPhone || '暂无' }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">VIP等级：</span>
            <el-tag :type="getVipTagType(selectedCustomer.vipLevel)">
              {{ selectedCustomer.vipLevel }}
            </el-tag>
          </div>
        </div>
      </el-card>
      
      <el-card class="form-card">
        <template #header>
          <div class="card-header">产品信息</div>
        </template>
        
        <el-form-item label="选择手机" prop="phoneID">
          <el-select 
            v-model="orderData.phoneID"
            placeholder="请选择手机型号" 
            filterable
            style="width: 100%"
            @change="handlePhoneChange"
          >
            <el-option
              v-for="phone in phones"
              :key="phone.phoneID"
              :label="`${phone.phoneName} (${phone.brandName})`"
              :value="phone.phoneID"
            >
              <div style="display: flex; justify-content: space-between">
                <span>{{ phone.phoneName }} ({{ phone.brandName }})</span>
                <span style="color: #f56c6c; font-weight: bold">
                  ¥{{ parseFloat(phone.price).toFixed(2) }}
                </span>
              </div>
            </el-option>
          </el-select>
        </el-form-item>
        
        <el-form-item v-if="selectedPhone" label="单价">
          <el-input 
            v-model="orderData.unitPrice" 
            disabled
            :prefix-icon="'¥'"
          />
        </el-form-item>
        
        <el-form-item label="购买数量" prop="quantity">
          <el-input-number 
            v-model="orderData.quantity" 
            :min="1" 
            :max="999"
            @change="calculateTotal"
          />
        </el-form-item>
        
        <el-form-item label="总金额">
          <el-input 
            v-model="orderData.totalAmount" 
            disabled
            :prefix-icon="'¥'"
          />
        </el-form-item>
      </el-card>
      
      <el-card class="form-card">
        <template #header>
          <div class="card-header">订单状态</div>
        </template>
        
        <el-form-item label="支付状态" prop="paymentStatus">
          <el-select v-model="orderData.paymentStatus">
            <el-option label="待支付" value="待支付" />
            <el-option label="已支付" value="已支付" />
            <el-option label="已取消" value="已取消" />
          </el-select>
        </el-form-item>
      </el-card>
      
      <div class="form-actions">
        <el-button @click="$router.push('/orders')">取消</el-button>
        <el-button type="primary" @click="submitForm">{{ isEdit ? '保存修改' : '创建订单' }}</el-button>
      </div>
    </el-form>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'

export default {
  name: 'CreateOrder',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const orderID = ref(route.params.id)
    const isEdit = computed(() => !!orderID.value)
    
    const loading = ref(false)
    const orderForm = ref(null)
    const customers = ref([])
    const phones = ref([])
    
    const orderData = reactive({
      orderID: null,
      customerID: null,
      phoneID: null,
      quantity: 1,
      unitPrice: 0,
      totalAmount: 0,
      paymentStatus: '待支付',
      orderDate: new Date().toISOString().split('T')[0]
    })

    const orderRules = {
      customerID: [{ required: true, message: '请选择客户', trigger: 'change' }],
      phoneID: [{ required: true, message: '请选择手机型号', trigger: 'change' }],
      quantity: [
        { required: true, message: '请输入购买数量', trigger: 'blur' },
        { type: 'number', min: 1, message: '数量必须大于0', trigger: 'blur' }
      ],
      paymentStatus: [{ required: true, message: '请选择支付状态', trigger: 'change' }]
    }

    // 计算属性：选中的客户
    const selectedCustomer = computed(() => {
      return customers.value.find(c => c.customerID === orderData.customerID) || null
    })

    // 计算属性：选中的手机
    const selectedPhone = computed(() => {
      return phones.value.find(p => p.phoneID === orderData.phoneID) || null
    })

    // 获取订单信息（编辑模式）
    const getOrderDetail = async () => {
      if (!isEdit.value) return
      
      loading.value = true
      try {
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/orders/${orderID.value}`)
        const orderDetail = response.data
        
        Object.keys(orderData).forEach(key => {
          if (orderDetail[key] !== undefined) {
            orderData[key] = orderDetail[key]
          }
        })
      } catch (error) {
        console.error('获取订单详情失败:', error)
        ElMessage.error('获取订单详情失败，请返回订单列表重试')
      } finally {
        loading.value = false
      }
    }

    // 获取客户列表
    const getCustomers = async () => {
      try {
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/customers`)
        customers.value = response.data.customers || []
      } catch (error) {
        console.error('获取客户列表失败:', error)
        ElMessage.warning('获取客户列表失败，请稍后重试')
      }
    }

    // 获取手机列表
    const getPhones = async () => {
      try {
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/phones`)
        phones.value = response.data.phones || []
      } catch (error) {
        console.error('获取手机列表失败:', error)
        ElMessage.warning('获取手机列表失败，请稍后重试')
      }
    }

    // 选择手机后更新单价
    const handlePhoneChange = () => {
      if (selectedPhone.value) {
        orderData.unitPrice = selectedPhone.value.price
        calculateTotal()
      }
    }

    // 计算总金额
    const calculateTotal = () => {
      if (orderData.unitPrice && orderData.quantity) {
        orderData.totalAmount = (orderData.unitPrice * orderData.quantity).toFixed(2)
      }
    }

    // 提交表单
    const submitForm = async () => {
      if (!orderForm.value) return
      
      await orderForm.value.validate(async (valid) => {
        if (valid) {
          loading.value = true
          try {
            if (isEdit.value) {
              await axios.put(`${process.env.VUE_APP_API_URL}/api/orders/${orderID.value}`, orderData)
              ElMessage.success('订单更新成功')
            } else {
              const response = await axios.post(`${process.env.VUE_APP_API_URL}/api/orders`, orderData)
              orderID.value = response.data.orderID
              ElMessage.success('订单创建成功')
            }
            
            // 跳转到订单详情页
            router.push(`/orders/${orderID.value}`)
          } catch (error) {
            console.error('提交订单失败:', error)
            ElMessage.error(isEdit.value ? '更新订单失败' : '创建订单失败')
          } finally {
            loading.value = false
          }
        }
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

    // 监听手机ID变化
    watch(() => orderData.phoneID, handlePhoneChange)

    onMounted(() => {
      Promise.all([
        getCustomers(),
        getPhones()
      ]).then(() => {
        if (isEdit.value) {
          getOrderDetail()
        }
      })
    })

    return {
      isEdit,
      loading,
      orderForm,
      orderData,
      orderRules,
      customers,
      phones,
      selectedCustomer,
      selectedPhone,
      handlePhoneChange,
      calculateTotal,
      submitForm,
      getVipTagType
    }
  }
}
</script>

<style scoped>
.create-order {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.form-card {
  margin-bottom: 20px;
}

.card-header {
  font-weight: bold;
}

.customer-info {
  background-color: #f8f9fa;
  border-radius: 4px;
  padding: 10px;
  margin-top: 10px;
  display: flex;
  gap: 20px;
}

.info-item {
  display: flex;
  align-items: center;
}

.info-label {
  font-weight: bold;
  margin-right: 5px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>
