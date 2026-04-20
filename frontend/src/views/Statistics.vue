<template>
  <div class="statistics">
    <h1>销售统计分析</h1>

    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-number">{{ totalSales }}</div>
          <div class="stat-title">总销售额</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-number">{{ totalOrders }}</div>
          <div class="stat-title">订单总数</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-number">{{ averageOrderValue }}</div>
          <div class="stat-title">平均订单金额</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-number">{{ totalCustomers }}</div>
          <div class="stat-title">客户总数</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>品牌销售分布</span>
              <el-select v-model="brandTimeRange" placeholder="时间范围" size="small">
                <el-option label="本月" value="month" />
                <el-option label="本季度" value="quarter" />
                <el-option label="今年" value="year" />
                <el-option label="全部" value="all" />
              </el-select>
            </div>
          </template>
          <div class="chart-container">
            <PieChart :chart-data="brandDataForChart" :options="pieChartOptions" />
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>月度销售趋势</span>
              <el-select v-model="saleTimeRange" placeholder="时间范围" size="small">
                <el-option label="近6个月" value="6" />
                <el-option label="今年" value="12" />
              </el-select>
            </div>
          </template>
          <div class="chart-container">
            <LineChart :chart-data="salesDataForChart" :options="lineChartOptions" />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>热门产品排行</span>
              <el-select v-model="productTimeRange" placeholder="时间范围" size="small">
                <el-option label="本月" value="month" />
                <el-option label="本季度" value="quarter" />
                <el-option label="今年" value="year" />
              </el-select>
            </div>
          </template>
          <div class="chart-container">
            <BarChart :chart-data="productDataForChart" :options="barChartOptions" />
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最近销售记录</span>
            </div>
          </template>
          <el-table :data="recentOrders" style="width: 100%">
            <el-table-column prop="orderID" label="订单ID" width="80" />
            <el-table-column prop="customerName" label="客户名称" min-width="150" />
            <el-table-column prop="phoneName" label="手机型号" min-width="150" />
            <el-table-column prop="orderDate" label="订单日期" min-width="150" />
            <el-table-column prop="quantity" label="数量" width="80" />
            <el-table-column label="总金额" min-width="120">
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
            <el-table-column label="操作" width="100">
              <template #default="scope">
                <el-button 
                  type="text"
                  size="small"
                  @click="$router.push(`/orders/${scope.row.orderID}`)">
                  查看详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { Pie as PieChart, Line as LineChart, Bar as BarChart } from 'vue-chartjs'
import { Chart, CategoryScale, LinearScale, PointElement, LineElement, BarElement, ArcElement, Title, Tooltip, Legend } from 'chart.js'
import { ElMessage } from 'element-plus'
import axios from 'axios'

// 注册 Chart.js 组件
Chart.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, ArcElement, Title, Tooltip, Legend)

export default {
  name: 'Statistics',
  components: {
    PieChart,
    LineChart,
    BarChart
  },
  setup() {
    const loading = ref(false)
    const totalSales = ref('¥0.00')
    const totalOrders = ref(0)
    const averageOrderValue = ref('¥0.00')
    const totalCustomers = ref(0)
    
    const brandTimeRange = ref('month')
    const saleTimeRange = ref('6')
    const productTimeRange = ref('month')
    
    // 品牌销售数据
    const brandSalesData = ref([])
    
    // 月度销售数据
    const monthlySalesData = ref([])
    
    // 热门产品数据
    const hotProductsData = ref([])
    
    // 最近订单数据
    const recentOrders = ref([])

    // 品牌销售分布图表数据
    const brandDataForChart = computed(() => {
      const labels = brandSalesData.value.map(item => item.brandName)
      const data = brandSalesData.value.map(item => item.totalSales)
      const backgroundColor = [
        '#4CAF50', '#FF9800', '#2196F3', '#9C27B0', '#E91E63',
        '#00BCD4', '#FFC107', '#8BC34A', '#3F51B5', '#607D8B'
      ]
      
      return {
        labels,
        datasets: [
          {
            label: '品牌销售额',
            data,
            backgroundColor: backgroundColor.slice(0, data.length)
          }
        ]
      }
    })
    
    // 月度销售趋势图表数据
    const salesDataForChart = computed(() => {
      const labels = monthlySalesData.value.map(item => item.month)
      const salesData = monthlySalesData.value.map(item => parseFloat(item.totalSales))
      const ordersData = monthlySalesData.value.map(item => item.orderCount)
      
      return {
        labels,
        datasets: [
          {
            label: '销售额',
            data: salesData,
            borderColor: '#409EFF',
            backgroundColor: 'rgba(64, 158, 255, 0.2)',
            tension: 0.4,
            yAxisID: 'y'
          },
          {
            label: '订单数',
            data: ordersData,
            borderColor: '#67C23A',
            backgroundColor: 'rgba(103, 194, 58, 0.2)',
            tension: 0.4,
            yAxisID: 'y1'
          }
        ]
      }
    })
    
    // 热门产品排行图表数据
    const productDataForChart = computed(() => {
      const labels = hotProductsData.value.map(item => item.phoneName)
      const salesData = hotProductsData.value.map(item => parseFloat(item.totalSales))
      const quantityData = hotProductsData.value.map(item => item.quantitySold)
      
      return {
        labels,
        datasets: [
          {
            label: '销售额',
            data: salesData,
            backgroundColor: 'rgba(64, 158, 255, 0.8)',
            yAxisID: 'y'
          },
          {
            label: '销量',
            data: quantityData,
            backgroundColor: 'rgba(245, 108, 108, 0.8)',
            yAxisID: 'y1'
          }
        ]
      }
    })
    
    // 图表配置
    const pieChartOptions = {
      responsive: true,
      plugins: {
        legend: {
          position: 'right'
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              const label = context.label || '';
              const value = context.formattedValue || '';
              return `${label}: ¥${value}`;
            }
          }
        }
      }
    }
    
    const lineChartOptions = {
      responsive: true,
      scales: {
        y: {
          type: 'linear',
          display: true,
          position: 'left',
          title: {
            display: true,
            text: '销售额 (元)'
          }
        },
        y1: {
          type: 'linear',
          display: true,
          position: 'right',
          grid: {
            drawOnChartArea: false
          },
          title: {
            display: true,
            text: '订单数'
          }
        }
      },
      plugins: {
        tooltip: {
          callbacks: {
            label: function(context) {
              let label = context.dataset.label || '';
              let value = context.formattedValue || '';
              return label === '销售额' ? `${label}: ¥${value}` : `${label}: ${value}`;
            }
          }
        }
      }
    }
    
    const barChartOptions = {
      responsive: true,
      scales: {
        y: {
          type: 'linear',
          display: true,
          position: 'left',
          title: {
            display: true,
            text: '销售额 (元)'
          }
        },
        y1: {
          type: 'linear',
          display: true,
          position: 'right',
          grid: {
            drawOnChartArea: false
          },
          title: {
            display: true,
            text: '销量 (台)'
          }
        }
      },
      plugins: {
        tooltip: {
          callbacks: {
            label: function(context) {
              let label = context.dataset.label || '';
              let value = context.formattedValue || '';
              return label === '销售额' ? `${label}: ¥${value}` : `${label}: ${value}台`;
            }
          }
        }
      }
    }

    // 获取仪表盘汇总数据
    const getDashboardSummary = async () => {
      loading.value = true
      try {
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/stats/dashboard`)
        
        // 更新汇总数据
        totalSales.value = `¥${parseFloat(response.data.totalSales || 0).toFixed(2)}`
        totalOrders.value = response.data.totalOrders || 0
        averageOrderValue.value = `¥${parseFloat(response.data.averageOrderValue || 0).toFixed(2)}`
        totalCustomers.value = response.data.totalCustomers || 0
        
      } catch (error) {
        console.error('获取仪表盘数据失败:', error)
        ElMessage.warning('获取统计数据失败，请稍后刷新页面')
      } finally {
        loading.value = false
      }
    }

    // 获取品牌销售分布数据
    const getBrandSalesData = async () => {
      try {
        const params = { timeRange: brandTimeRange.value }
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/stats/brand-sales`, { params })
        brandSalesData.value = response.data || []
      } catch (error) {
        console.error('获取品牌销售数据失败:', error)
      }
    }

    // 获取月度销售趋势数据
    const getMonthlySalesData = async () => {
      try {
        const params = { months: saleTimeRange.value }
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/stats/monthly-sales`, { params })
        monthlySalesData.value = response.data || []
      } catch (error) {
        console.error('获取月度销售数据失败:', error)
      }
    }

    // 获取热门产品数据
    const getHotProductsData = async () => {
      try {
        const params = { timeRange: productTimeRange.value }
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/stats/hot-products`, { params })
        hotProductsData.value = response.data || []
      } catch (error) {
        console.error('获取热门产品数据失败:', error)
      }
    }

    // 获取最近订单数据
    const getRecentOrders = async () => {
      try {
        const params = { limit: 5 }
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/api/orders/recent`, { params })
        recentOrders.value = response.data || []
      } catch (error) {
        console.error('获取最近订单数据失败:', error)
      }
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

    // 监听时间范围变化
    watch(brandTimeRange, getBrandSalesData)
    watch(saleTimeRange, getMonthlySalesData)
    watch(productTimeRange, getHotProductsData)

    onMounted(() => {
      // 加载所有统计数据
      getDashboardSummary()
      getBrandSalesData()
      getMonthlySalesData()
      getHotProductsData()
      getRecentOrders()
    })

    return {
      totalSales,
      totalOrders,
      averageOrderValue,
      totalCustomers,
      brandTimeRange,
      saleTimeRange,
      productTimeRange,
      brandDataForChart,
      salesDataForChart,
      productDataForChart,
      recentOrders,
      pieChartOptions,
      lineChartOptions,
      barChartOptions,
      getStatusTagType
    }
  }
}
</script>

<style scoped>
.statistics {
  padding: 20px;
}

.stat-card {
  height: 120px;
  text-align: center;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.stat-number {
  font-size: 28px;
  font-weight: bold;
  color: #409EFF;
  margin-bottom: 10px;
}

.stat-title {
  font-size: 16px;
  color: #606266;
}

.chart-row {
  margin-top: 20px;
}

.chart-card {
  min-height: 400px;
}

.chart-container {
  height: 350px;
  position: relative;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
