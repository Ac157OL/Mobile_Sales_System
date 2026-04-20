<template>
  <div class="order-detail">
    <div v-if="loading" class="loading-container">
      <el-skeleton :rows="10" animated />
    </div>
    
    <div v-else class="order-container">
      <div class="page-header">
        <h1>订单详情 #{{ orderID }}</h1>
        <div class="header-actions">
          <el-button type="primary" @click="$router.push('/orders')">返回订单列表</el-button>
        </div>
      </div>
      
      <!-- 订单信息 -->
      <el-card class="detail-card">
        <template #header>
          <div class="card-header">
            <span>订单基本信息</span>
            <el-tag :type="getStatusTagType(order.paymentStatus)">{{ order.paymentStatus }}</el-tag>
          </div>
        </template>
        
        <div class="order-info">
          <div class="info-row">
            <div class="info-item">
              <span class="label">订单号：</span>
              <span class="value">{{ order.orderID }}</span>
            </div>
            <div class="info-item">
              <span class="label">下单日期：</span>
              <span class="value">{{ order.orderDate }}</span>
            </div>
          </div>
          
          <div class="info-row">
            <div class="info-item">
              <span class="label">客户名称：</span>
              <span class="value">{{ order.customerName }}</span>
            </div>
            <div class="info-item">
              <span class="label">联系电话：</span>
              <span class="value">{{ order.contactPhone || '暂无' }}</span>
            </div>
          </div>
        </div>
      </el-card>
      
      <!-- 商品信息 -->
      <el-card class="detail-card">
        <template #header>
          <div class="card-header">
            <span>购买商品</span>
          </div>
        </template>
        
        <el-table :data="[phoneDetails]" border style="width: 100%">
          <el-table-column prop="phoneName" label="手机型号" min-width="150" />
          <el-table-column prop="brandName" label="品牌" width="150" />
          <el-table-column prop="quantity" label="数量" width="100" />
          <el-table-column prop="unitPrice" label="单价" width="150">
            <template #default="scope">
              ¥{{ parseFloat(scope.row.unitPrice).toFixed(2) }}
            </template>
          </el-table-column>
          <el-table-column prop="totalAmount" label="小计" width="150">
            <template #default="scope">
              ¥{{ parseFloat(scope.row.totalAmount).toFixed(2) }}
            </template>
          </el-table-column>
        </el-table>
        
        <div class="order-summary">
          <div class="total-row">
            <span class="total-label">总金额：</span>
            <span class="total-value">¥{{ parseFloat(order.totalAmount).toFixed(2) }}</span>
          </div>
        </div>
      </el-card>
      
      <!-- 操作区域 -->
      <div class="action-buttons">
        <el-button type="primary" @click="editOrder">编辑订单</el-button>
        <el-button v-if="order.paymentStatus === '待支付'" type="success" @click="updatePaymentStatus('已支付')">
          标记为已支付
        </el-button>
        <el-button v-if="order.paymentStatus !== '已取消'" type="danger" @click="updatePaymentStatus('已取消')">
          取消订单
        </el-button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

export default {
  name: 'OrderDetail',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const orderID = ref(route.params.id)
    const loading = ref(true)
    const order = reactive({
      orderID: '',
      customerName: '',
      contactPhone: '',
      phoneName: '',
      brandName: '',
      quantity: 0,
      unitPrice: 0,
      totalAmount: 0,
      orderDate: '',
      paymentStatus: ''
    })
    
    const phoneDetails = reactive({
      phoneName: '',
      brandName: '',
      quantity: 0,
      unitPrice: 0,
      totalAmount: 0
    })

    // 获取订单详情
    const getOrderDetail = async () => {
      loading.value = true
      try {
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/orders/${orderID.value}`)
        Object.assign(order, response.data)
        
        // 初始化购买商品信息
        Object.assign(phoneDetails, {
          phoneName: order.phoneName,
          brandName: order.brandName,
          quantity: order.quantity,
          unitPrice: order.unitPrice,
          totalAmount: order.totalAmount
        })

      } catch (error) {
        console.error('获取订单详情失败:', error)
        ElMessage.error('获取订单详情失败，请稍后重试')
      } finally {
        loading.value = false
      }
    }

    // 编辑订单
    const editOrder = () => {
      router.push(`/orders/edit/${orderID.value}`)
    }

    // 更新支付状态
    const updatePaymentStatus = (status) => {
      const message = status === '已支付' ? '确定要将订单标记为已支付吗？' : '确定要取消此订单吗？此操作不可恢复！'
      const type = status === '已支付' ? 'info' : 'warning'
      
      ElMessageBox.confirm(message, '确认操作', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type
      }).then(async () => {
        try {
          await axios.put(`${process.env.VUE_APP_API_URL}/api/orders/${orderID.value}/status`, {
            status
          })
          
          order.paymentStatus = status
          ElMessage.success(`订单状态已更新为"${status}"`)
        } catch (error) {
          console.error('更新订单状态失败:', error)
          ElMessage.error('更新订单状态失败，请稍后重试')
        }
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
      getOrderDetail()
    })

    return {
      orderID,
      loading,
      order,
      phoneDetails,
      editOrder,
      updatePaymentStatus,
      getStatusTagType
    }
  }
}
</script>

<style scoped>
.order-detail {
  padding: 20px;
}

.loading-container {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.detail-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.order-info {
  padding: 10px 0;
}

.info-row {
  display: flex;
  margin-bottom: 15px;
}

.info-item {
  flex: 1;
  display: flex;
  align-items: center;
}

.label {
  font-weight: bold;
  width: 100px;
}

.order-summary {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  margin-top: 20px;
  padding-top: 10px;
  border-top: 1px solid #ebeef5;
}

.total-row {
  display: flex;
  align-items: center;
}

.total-label {
  font-weight: bold;
  margin-right: 10px;
}

.total-value {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}
</style>
