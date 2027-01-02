<template>
  <div class="ai-page-container">
    <!-- 左侧侧边栏 -->
    <div class="sidebar">
      <div class="sidebar-header">
        <div class="header-content">
          <div class="left-section">
            <h3>AI 助手</h3>
          </div>
          <button class="new-chat-btn" @click="createNewChat">
            <el-icon><Plus /></el-icon>
            <span>新建对话</span>
          </button>
        </div>
      </div>
      <div class="chat-list">
        <div class="group-title">最近对话</div>
        <div
          v-for="chat in chatList.slice(0, 10)"
          :key="chat.id"
          class="chat-item"
          :title="chat.title"
          @click="openChat(chat.chat_id)"
        >
          {{ chat.title}}
        </div>
      </div>
    </div>
    <!-- 右侧主对话区 -->
    <Dialogue ref="dialogue" />
  </div>
</template>

<script>
import Dialogue from '@/components/ai/dialogue.vue'
import { useAiStore } from '@/store/ai'
import { Plus } from '@element-plus/icons-vue'
import dialogueApi from '@/api/ai/dialogue.js'
export default {
  name: 'AIPage',
  components: {
    Dialogue,
    Plus
  },
  setup() {
    const aiStore = useAiStore()
    return {
      aiStore
    }
  },
  data() {
    return {
      chatList: []
    }
  },
  created() {
    // 页面创建时获取历史记录
    this.fetchChatHistory()
  },
  methods: {
    openChat(id){
      dialogueApi.getDetails(id).then(res => {
        this.aiStore.setCurrentDialogueId(res.data.chat_id)
        // 将消息数据传递给 Dialogue 组件
        this.$refs.dialogue.setMessages(res.data.messages)
      })
    },
    createNewChat() {
      this.aiStore.clearCurrentDialogue()
      // 清除对话组件中的消息
      this.$refs.dialogue.setMessages([])
    },
    async fetchChatHistory() {
      try {
        const res = await dialogueApi.getHistory()
        // 假设后端返回 [{id, title}] 或 [{chat_id, title}]
        if (res.data && res.data.history) {
          this.chatList = res.data.history
        }
      } catch (e) {
        console.error('获取历史会话失败', e)
      }
    }
  }
}
</script>

<style lang="less" scoped>
@import '@/assets/less/ai.less';

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  
  .left-section {
    h3 {
      margin: 0;
    }
  }

  .new-chat-btn {
    font-size: 14px;
    padding: 8px 16px;
  }
}

.sidebar {
  .sidebar-header {
    padding: 24px 8px 0;
  }

  .group-title {
    margin: 18px 0 8px 24px;
  }
}

/* ============ Art Design AI 页面布局 ============ */
.ai-page-container {
  display: flex;
  align-items: stretch;
  gap: 16px;
  width: 1400px;
  max-width: calc(100% - 48px);
  height: 800px;
  max-height: calc(100vh - 110px);
  min-height: 600px;
  margin: 24px auto 0;
  box-sizing: border-box;
}

.ai-page-container .sidebar {
  width: 250px;
  flex-shrink: 0;
  height: 100%;
  margin-right: 0;
  background: #fff;
  border: 1px solid #f0f1f3;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-sizing: border-box;
}

.ai-page-container .sidebar .sidebar-header {
  padding: 16px 14px 10px;
  border-bottom: 1px solid #f5f6f8;
  font-size: 16px;
  font-weight: 600;
  color: #1f2329;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 !important;

  .left-section {
    h3 {
      margin: 0;
      font-size: 17px;
      font-weight: 600;
      color: #1f2329;
    }
  }
}

.new-chat-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 34px;
  padding: 0 12px;
  border: none;
  border-radius: 8px;
  background: #2f6fed;
  color: #fff;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}

.new-chat-btn:hover {
  background: #235bd0;
}

.ai-page-container .sidebar .group-title {
  margin: 16px 16px 8px;
  font-size: 12px;
  font-weight: 500;
  color: #9aa0aa;
}

.ai-page-container .sidebar .chat-item {
  margin: 0 10px 4px;
  padding: 10px 12px;
  border-radius: 8px;
  font-size: 14px;
  color: #1f2329;
  background: transparent;
  border: none;
  transition: background 0.2s;
}

.ai-page-container .sidebar .chat-item:hover {
  background: #f4f5f7;
  color: #1f2329;
}
</style>