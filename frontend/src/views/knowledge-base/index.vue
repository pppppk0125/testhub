<template>
  <div class="knowledge-base-page">
    <div class="page-header">
      <h2>{{ $t('knowledgeBase.title') }}</h2>
      <el-button type="primary" @click="handleAdd">
        <i class="el-icon-plus"></i>
        {{ $t('knowledgeBase.add') }}
      </el-button>
    </div>

    <!-- 搜索栏 -->
    <div class="search-bar">
      <el-input
        v-model="searchQuery"
        :placeholder="$t('common.search')"
        clearable
        style="width: 300px"
        @keyup.enter="handleSearch"
      >
        <template #prefix>
          <i class="el-icon-search"></i>
        </template>
      </el-input>
      <el-select v-model="filterType" :placeholder="$t('knowledgeBase.type')" clearable style="width: 150px; margin-left: 10px;">
        <el-option label="Dify Knowledge" value="dify" />
      </el-select>
    </div>

    <!-- 知识库列表 -->
    <el-table :data="knowledgeBases" v-loading="loading" stripe>
      <el-table-column prop="name" :label="$t('knowledgeBase.name')" min-width="150" />
      <el-table-column prop="knowledge_type_display" :label="$t('knowledgeBase.type')" width="120" />
      <el-table-column prop="description" :label="$t('knowledgeBase.descriptionLabel')" min-width="200" show-overflow-tooltip />
      <el-table-column prop="default_top_k" label="TopK" width="80" />
      <el-table-column prop="default_weight" :label="$t('knowledgeBase.weight')" width="80" />
      <el-table-column prop="is_active" :label="$t('knowledgeBase.isActive')" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'">
            {{ row.is_active ? $t('common.yes') : $t('common.no') }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column :label="$t('common.operation')" width="250" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="handleTest(row)">{{ $t('knowledgeBase.test') }}</el-button>
          <el-button size="small" type="primary" @click="handleEdit(row)">{{ $t('common.edit') }}</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">{{ $t('common.delete') }}</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
      />
    </div>

    <!-- 添加/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? $t('knowledgeBase.edit') : $t('knowledgeBase.add')"
      width="600px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-form-item :label="$t('knowledgeBase.name')" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item :label="$t('knowledgeBase.type')" prop="knowledge_type">
          <el-select v-model="form.knowledge_type" style="width: 100%">
            <el-option label="Dify Knowledge" value="dify" />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('knowledgeBase.descriptionLabel')">
          <el-input v-model="form.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item :label="$t('knowledgeBase.apiUrl')" prop="api_url">
          <el-input v-model="form.api_url" placeholder="https://dify.example.com/v1" />
        </el-form-item>
        <el-form-item :label="$t('knowledgeBase.apiKey')" prop="api_key">
          <el-input v-model="form.api_key" type="password" show-password />
        </el-form-item>
        <el-form-item :label="$t('knowledgeBase.knowledgeId')" prop="knowledge_id">
          <el-input v-model="form.knowledge_id" />
        </el-form-item>
        <el-divider>{{ $t('knowledgeBase.retrievalConfig') }}</el-divider>
        <el-form-item :label="$t('knowledgeBase.defaultTopK')">
          <el-input-number v-model="form.default_top_k" :min="1" :max="20" />
        </el-form-item>
        <el-form-item :label="$t('knowledgeBase.defaultScoreThreshold')">
          <el-slider v-model="form.default_score_threshold" :min="0" :max="1" :step="0.1" show-stops />
        </el-form-item>
        <el-form-item :label="$t('knowledgeBase.defaultWeight')">
          <el-slider v-model="form.default_weight" :min="0.1" :max="2" :step="0.1" show-stops />
        </el-form-item>
        <el-form-item :label="$t('knowledgeBase.isActive')">
          <el-switch v-model="form.is_active" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">{{ $t('common.cancel') }}</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">{{ $t('common.save') }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getKnowledgeBases,
  createKnowledgeBase,
  updateKnowledgeBase,
  deleteKnowledgeBase,
  testKnowledgeBaseConnection
} from '@/api/knowledge-base'

export default {
  name: 'KnowledgeBasePage',
  setup() {
    const { t } = useI18n()
    const loading = ref(false)
    const knowledgeBases = ref([])
    const searchQuery = ref('')
    const filterType = ref('')
    const dialogVisible = ref(false)
    const isEdit = ref(false)
    const submitting = ref(false)
    const formRef = ref(null)
    
    const pagination = reactive({
      page: 1,
      pageSize: 10,
      total: 0
    })
    
    const form = reactive({
      name: '',
      knowledge_type: 'dify',
      description: '',
      api_url: '',
      api_key: '',
      knowledge_id: '',
      default_top_k: 5,
      default_score_threshold: 0.5,
      default_weight: 1.0,
      is_active: true
    })
    
    const rules = {
      name: [{ required: true, message: t('knowledgeBase.nameRequired'), trigger: 'blur' }],
      api_url: [{ required: true, message: t('knowledgeBase.apiUrlRequired'), trigger: 'blur' }],
      api_key: [{ required: true, message: t('knowledgeBase.apiKeyRequired'), trigger: 'blur' }],
      knowledge_id: [{ required: true, message: t('knowledgeBase.knowledgeIdRequired'), trigger: 'blur' }]
    }
    
    const loadData = async () => {
      loading.value = true
      try {
        const params = {
          page: pagination.page,
          page_size: pagination.pageSize,
          search: searchQuery.value,
          knowledge_type: filterType.value
        }
        // @ts-ignore
        const res = await getKnowledgeBases(params)
        // @ts-ignore
        knowledgeBases.value = res.data?.results || []
        // @ts-ignore
        pagination.total = res.data?.count || 0
      } catch (error) {
        console.error('加载知识库失败:', error)
        ElMessage.error(t('common.loadFailed'))
      } finally {
        loading.value = false
      }
    }
    
    const handleSearch = () => {
      pagination.page = 1
      loadData()
    }
    
    const handleSizeChange = (size) => {
      pagination.pageSize = size
      loadData()
    }
    
    const handlePageChange = (page) => {
      pagination.page = page
      loadData()
    }
    
    const handleAdd = () => {
      isEdit.value = false
      Object.assign(form, {
        name: '',
        knowledge_type: 'dify',
        description: '',
        api_url: '',
        api_key: '',
        knowledge_id: '',
        default_top_k: 5,
        default_score_threshold: 0.5,
        default_weight: 1.0,
        is_active: true
      })
      dialogVisible.value = true
    }
    
    const handleEdit = (row) => {
      isEdit.value = true
      Object.assign(form, { ...row })
      dialogVisible.value = true
    }
    
    const handleSubmit = async () => {
      const valid = await formRef.value?.validate().catch(() => false)
      if (!valid) return
      
      submitting.value = true
      try {
        if (isEdit.value) {
          // @ts-ignore
          await updateKnowledgeBase(form.id, form)
          ElMessage.success(t('knowledgeBase.updateSuccess'))
        } else {
          // @ts-ignore
          await createKnowledgeBase(form)
          ElMessage.success(t('knowledgeBase.addSuccess'))
        }
        dialogVisible.value = false
        loadData()
      } catch (error) {
        console.error('保存失败:', error)
        ElMessage.error(t('common.saveFailed'))
      } finally {
        submitting.value = false
      }
    }
    
    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm(
          t('common.deleteConfirm'),
          t('common.confirm'),
          { type: 'warning' }
        )
        // @ts-ignore
        await deleteKnowledgeBase(row.id)
        ElMessage.success(t('knowledgeBase.deleteSuccess'))
        loadData()
      } catch (error) {
        if (error !== 'cancel') {
          console.error('删除失败:', error)
          ElMessage.error(t('common.deleteFailed'))
        }
      }
    }
    
    const handleTest = async (row) => {
      try {
        // @ts-ignore
        const res = await testKnowledgeBaseConnection(row.id)
        // @ts-ignore
        if (res.data?.success) {
          ElMessage.success(t('knowledgeBase.testSuccess'))
        } else {
          // @ts-ignore
          ElMessage.error(res.data?.message || t('knowledgeBase.testFailed'))
        }
      } catch (error) {
        console.error('测试失败:', error)
        ElMessage.error(t('knowledgeBase.testFailed'))
      }
    }
    
    onMounted(() => {
      loadData()
    })
    
    return {
      loading,
      knowledgeBases,
      searchQuery,
      filterType,
      pagination,
      dialogVisible,
      isEdit,
      submitting,
      formRef,
      form,
      rules,
      handleSearch,
      handleSizeChange,
      handlePageChange,
      handleAdd,
      handleEdit,
      handleSubmit,
      handleDelete,
      handleTest
    }
  }
}
</script>

<style scoped>
.knowledge-base-page {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.search-bar {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  text-align: right;
}
</style>
