<template>
  <div class="knowledge-base-selector">
    <div class="selector-header">
      <span class="selector-title">📚 {{ $t('knowledgeBase.title') }}</span>
      <span class="selector-desc">{{ $t('knowledgeBase.description') }}</span>
    </div>

    <!-- 知识库选择 -->
    <div class="kb-list">
      <el-checkbox-group v-model="selectedKBIds" @change="handleSelectionChange">
        <div v-for="kb in knowledgeBases" :key="kb.id" class="kb-item">
          <el-checkbox :label="kb.id">
            <div class="kb-info">
              <span class="kb-name">{{ kb.name }}</span>
              <el-tag size="small" type="info">{{ kb.knowledge_type_display }}</el-tag>
              <el-tooltip v-if="kb.description" :content="kb.description" placement="top">
                <i class="el-icon-question"></i>
              </el-tooltip>
            </div>
          </el-checkbox>
          
          <!-- 选中后的配置 -->
          <div v-if="isSelected(kb.id)" class="kb-config">
            <div class="config-row">
              <span class="config-label">TopK:</span>
              <el-input-number 
                v-model="getKBConfig(kb.id).top_k" 
                :min="1" 
                :max="20" 
                size="mini"
                @change="updateKBConfig(kb.id, 'top_k', $event)"
              />
            </div>
            <div class="config-row">
              <span class="config-label">{{ $t('knowledgeBase.weight') }}:</span>
              <el-slider 
                v-model="getKBConfig(kb.id).weight" 
                :min="0.1" 
                :max="2" 
                :step="0.1"
                style="width: 120px;"
                @change="updateKBConfig(kb.id, 'weight', $event)"
              />
              <span class="weight-value">{{ getKBConfig(kb.id).weight }}</span>
            </div>
          </div>
        </div>
      </el-checkbox-group>
    </div>

    <!-- 检索策略配置 -->
    <div class="retrieval-config">
      <div class="config-title">{{ $t('knowledgeBase.retrievalConfig') }}</div>
      <div class="config-items">
        <el-form :model="localRetrievalConfig" label-width="120px" size="small">
          <el-form-item :label="$t('knowledgeBase.rerank')">
            <el-switch v-model="localRetrievalConfig.rerank" @change="updateRetrievalConfig" />
          </el-form-item>
          <el-form-item :label="$t('knowledgeBase.compress')">
            <el-switch v-model="localRetrievalConfig.compress" @change="updateRetrievalConfig" />
          </el-form-item>
          <el-form-item :label="$t('knowledgeBase.maxTokens')">
            <el-input-number 
              v-model="localRetrievalConfig.max_context_tokens" 
              :min="500" 
              :max="4000" 
              :step="100"
              @change="updateRetrievalConfig"
            />
          </el-form-item>
        </el-form>
      </div>
    </div>

    <!-- 引用展示开关 -->
    <div class="citation-toggle">
      <el-checkbox v-model="localShowCitations" @change="updateShowCitations">
        {{ $t('knowledgeBase.showCitations') }}
      </el-checkbox>
    </div>
  </div>
</template>

<script>
import { getKnowledgeBases } from '@/api/knowledge-base'

export default {
  name: 'KnowledgeBaseSelector',
  
  props: {
    modelValue: {
      type: Object,
      default: () => ({
        knowledge_base_configs: [],
        retrieval_config: {
          strategy: 'similarity',
          rerank: true,
          compress: true,
          max_context_tokens: 2000
        },
        show_citations: false
      })
    }
  },

  data() {
    return {
      knowledgeBases: [],
      selectedKBIds: [],
      kbConfigs: {},
      localRetrievalConfig: {
        strategy: 'similarity',
        rerank: true,
        compress: true,
        max_context_tokens: 2000
      },
      localShowCitations: false
    }
  },

  watch: {
    modelValue: {
      immediate: true,
      handler(newVal) {
        if (newVal.knowledge_base_configs) {
          this.selectedKBIds = newVal.knowledge_base_configs.map(cfg => cfg.kb_id)
          this.kbConfigs = {}
          newVal.knowledge_base_configs.forEach(cfg => {
            this.kbConfigs[cfg.kb_id] = {
              top_k: cfg.top_k || 5,
              weight: cfg.weight || 1.0
            }
          })
        }
        if (newVal.retrieval_config) {
          this.localRetrievalConfig = { ...newVal.retrieval_config }
        }
        if (newVal.show_citations !== undefined) {
          this.localShowCitations = newVal.show_citations
        }
      }
    }
  },

  mounted() {
    this.loadKnowledgeBases()
  },

  methods: {
    async loadKnowledgeBases() {
      try {
        const res = await getKnowledgeBases({ is_active: true })
        // @ts-ignore
        this.knowledgeBases = res.data?.results || []
      } catch (error) {
        console.error('加载知识库失败:', error)
      }
    },

    isSelected(kbId) {
      return this.selectedKBIds.includes(kbId)
    },

    getKBConfig(kbId) {
      if (!this.kbConfigs[kbId]) {
        const kb = this.knowledgeBases.find(k => k.id === kbId)
        this.kbConfigs[kbId] = {
          top_k: kb?.default_top_k || 5,
          weight: kb?.default_weight || 1.0
        }
      }
      return this.kbConfigs[kbId]
    },

    updateKBConfig(kbId, key, value) {
      if (!this.kbConfigs[kbId]) {
        this.kbConfigs[kbId] = {}
      }
      this.kbConfigs[kbId][key] = value
      this.emitChange()
    },

    handleSelectionChange() {
      this.emitChange()
    },

    updateRetrievalConfig() {
      this.emitChange()
    },

    updateShowCitations() {
      this.emitChange()
    },

    emitChange() {
      const knowledgeBaseConfigs = this.selectedKBIds.map(kbId => ({
        kb_id: kbId,
        top_k: this.getKBConfig(kbId).top_k,
        weight: this.getKBConfig(kbId).weight
      }))

      const emitData = {
        knowledge_base_configs: knowledgeBaseConfigs,
        retrieval_config: { ...this.localRetrievalConfig },
        show_citations: this.localShowCitations
      }
      
      console.log('KnowledgeBaseSelector emit:', emitData)
      this.$emit('update:modelValue', emitData)
    }
  }
}
</script>

<style scoped>
.knowledge-base-selector {
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-top: 16px;
}

.selector-header {
  margin-bottom: 16px;
}

.selector-title {
  font-size: 16px;
  font-weight: 600;
  margin-right: 8px;
}

.selector-desc {
  font-size: 12px;
  color: #909399;
}

.kb-list {
  margin-bottom: 16px;
}

.kb-item {
  padding: 12px;
  background: #fff;
  border-radius: 4px;
  margin-bottom: 8px;
}

.kb-info {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-left: 8px;
}

.kb-name {
  font-weight: 500;
}

.kb-config {
  margin-top: 12px;
  padding-left: 24px;
  border-left: 2px solid #e4e7ed;
}

.config-row {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.config-label {
  width: 60px;
  font-size: 12px;
  color: #606266;
}

.weight-value {
  margin-left: 8px;
  font-size: 12px;
  color: #606266;
  min-width: 30px;
}

.retrieval-config {
  margin-bottom: 16px;
  padding: 12px;
  background: #fff;
  border-radius: 4px;
}

.config-title {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 12px;
}

.citation-toggle {
  padding: 12px;
  background: #fff;
  border-radius: 4px;
}
</style>
