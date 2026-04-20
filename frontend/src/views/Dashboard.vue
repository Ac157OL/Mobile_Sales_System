<template>
  <Layout>
    <div class="dashboard-container">
      <el-row :gutter="20">
        <!-- 统计卡片 -->
        <el-col :span="6" v-for="(item, index) in statCards" :key="index">
          <el-card class="stat-card" shadow="hover">
            <div class="stat-card-content">
              <div class="stat-value">{{ formatValue(item.value) }}</div>
              <div class="stat-title">{{ item.title }}</div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-row :gutter="20" class="mt-20">
        <!-- 近期订单 -->
        <el-col :span="12">
          <el-card class="box-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <span>近期订单</span>
                <el-button @click="goToOrders" text>查看全部</el-button>
              </div>
            </template>
            <el-table :data="recentOrders" style="width: 100%">
              <el-table-column prop="orderId" label="订单ID" width="80"></el-table-column>
              <el-table-column prop="customerName" label="客户名称"></el-table-column>
              <el-table-column prop="orderDate" label="订单日期"></el-table-column>
              <el-table-column prop="totalAmount" label="金额">
                <template #default="scope">
                  ¥{{ scope.row.totalAmount.toFixed(2) }}
                </template>
              </el-table-column>
              <el-table-column fixed="right" label="操作" width="120">
                <template #default="scope">
                  <el-button @click="viewOrder(scope.row.orderId)" type="text" size="small">查看</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>

        <!-- 热销手机 -->
        <el-col :span="12">
          <el-card class="box-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <span>热销手机</span>
              </div>
            </template>
            <el-table :data="topPhones" style="width: 100%">
              <el-table-column prop="model" label="型号"></el-table-column>
              <el-table-column prop="brandName" label="品牌"></el-table-column>
              <el-table-column prop="totalSold" label="销售数量"></el-table-column>
              <el-table-column prop="totalRevenue" label="销售额">
                <template #default="scope">
                  ¥{{ scope.row.totalRevenue.toFixed(2) }}
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </Layout>
</template>

<script>
import { onMounted, computed, ref } from 'vue';
import { useStore } from 'vuex';
import { useRouter } from 'vue-router';
import Layout from '../components/Layout.vue';
import axios from 'axios';

export default {
  name: 'Dashboard',
  components: {
    Layout
  },
  setup() {
    const store = useStore();
    const router = useRouter();
    const dashboardStats = computed(() => store.state.dashboardStats);
    const recentOrders = ref([]);
    const topPhones = ref([]);

    const statCards = computed(() => {
      if (!dashboardStats.value) return [];
      return [
        { title: '总销售额', value: dashboardStats.value.totalSales },
        { title: '订单总数', value: dashboardStats.value.totalOrders },
        { title: '客户总数', value: dashboardStats.value.totalCustomers },
        { title: 'VIP客户数', value: dashboardStats.value.vipCustomers },
      ];
    });

    const formatValue = (value) => {
      if (typeof value === 'undefined') return '-';
      if (typeof value === 'number' && !Number.isInteger(value)) {
        return '¥' + value.toFixed(2);
      }
      return value;
    };

    const goToOrders = () => {
      router.push('/orders');
    };

    const viewOrder = (orderId) => {
      router.push(`/orders/${orderId}`);
    };

    onMounted(async () => {
      try {
        await store.dispatch('fetchDashboardStats');
        
        // 获取近期订单
        const ordersResponse = await axios.get('/api/orders');
        recentOrders.value = ordersResponse.data.slice(0, 5);
        
        // 获取热销手机
        const topPhonesResponse = await axios.get('/api/stats/top-phones');
        topPhones.value = topPhonesResponse.data.slice(0, 5);
      } catch (error) {
        console.error('获取仪表盘数据失败:', error);
      }
    });

    return {
      dashboardStats,
      statCards,
      formatValue,
      recentOrders,
      topPhones,
      goToOrders,
      viewOrder
    };
  }
};
</script>

<style scoped>
.dashboard-container {
  width: 100%;
}

.stat-card {
  height: 120px;
  margin-bottom: 20px;
  display: flex;
  justify-content: center;
  align-items: center;
}

.stat-card-content {
  text-align: center;
}

.stat-value {
  font-size: 30px;
  font-weight: bold;
  color: #409EFF;
  line-height: 1.2;
}

.stat-title {
  font-size: 14px;
  color: #606266;
  margin-top: 10px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.mt-20 {
  margin-top: 20px;
}
</style>
