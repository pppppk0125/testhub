<template>
  <div v-if="citations && citations.length > 0" class="citation-panel">
    <div class="citation-header">
      <i class="el-icon-document"></i>
      <span>{{ $t('knowledgeBase.citations') }} ({{ citations.length }})</span>
    </div>
    
    <el-collapse v-model="activeNames">
      <el-collapse-item 
        v-for="(citation, index) in citations" 
        :key="index"
        :name="String(index)"
      >
        <template #title>
          <div class="citation-title">
            <span class="citation-index">[{{ index + 1 }}]</span>
            <span class="citation-kb">{{ citation.kb_name }}</span>
            <span class="citation-doc">{{ citation.document_name }}</span>
            <el-tag size="mini" :type="getScoreType(citation.score)">
              {{ formatScore(citation.score) }}
            </el-tag>
          </div>
        </template>
        
        <div class="citation-content">
          <p>{{ citation.content }}</p>
        </div>
      </el-collapse-item>
    </el-collapse>
  </div>
</template>

<script>
export default {
  name: 'CitationPanel',
  
  props: {
    citations: {
      // @ts-ignore
      type: Array,
      default: () => []
    }
  },

  data() {
    return {
      activeNames: []
    }
  },

  methods: {
    getScoreType(score) {
      if (score >= 0.8) return 'success'
      if (score >= 0.5) return 'warning'
      return 'info'
    },
    
    formatScore(score) {
      return `${(score * 100).toFixed(1)}%`
    }
  }
}
</script>

<style scoped>
.citation-panel {
  margin-top: 16px;
  padding: 16px;
  background: #f0f9ff;
  border: 1px solid #b3d8ff;
  border-radius: 8px;
}

.citation-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 500;
  color: #409eff;
  margin-bottom: 12px;
}

.citation-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.citation-index {
  font-weight: 600;
  color: #409eff;
}

.citation-kb {
  font-weight: 500;
}

.citation-doc {
  color: #606266;
  font-size: 12px;
}

.citation-content {
  padding: 8px 12px;
  background: #fff;
  border-radius: 4px;
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
}

.citation-content p {
  margin: 0;
}
</style>
