<template>
<!--  { 'sidebar-mode': isSidebar }-->
  <div :class="['ai-assistant']">
    <div class="ai-assistant-header">
      <el-avatar
        :size="30"
        src="/ai.png"
        class="avatar-left"
      />
      <p>AI Assistant</p>
    </div>
    <div class="ai-assistant-content art-assistant-list" ref="chatListRef">
      <div v-for="msg in messages" :key="msg.id" :class="['art-msg-row', msg.role]">
        <template v-if="msg.role === 'assistant'">
          <!-- AI 尚未回答：只展示思考过程 -->
          <template v-if="!msg.content && (msg.reasoning || loading)">
            <div class="think-panel think-standalone">
              <div class="think-header" @click="toggleReasoning(msg)">
                <svg class="think-icon" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8">
                  <circle cx="12" cy="12" r="2.2" fill="currentColor" stroke="none" />
                  <ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(45 12 12)" />
                  <ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(-45 12 12)" />
                </svg>
                <span class="think-title">正在思考</span>
                <svg class="think-chevron" :class="{ open: isReasoningOpen(msg) }" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M6 9l6 6 6-6" />
                </svg>
              </div>
              <div v-if="isReasoningOpen(msg)" class="think-body">
                <div v-if="reasoningParagraphs(msg).length" class="think-timeline">
                  <div v-for="(para, idx) in reasoningParagraphs(msg)" :key="idx" class="think-para">
                    <span v-if="idx === 0" class="think-dot"></span>
                    <div class="think-text" :class="{ 'is-latest': idx === reasoningParagraphs(msg).length - 1 }">{{ para }}</div>
                  </div>
                </div>
                <div v-else class="think-waiting">
                  <span class="dot"></span><span class="dot"></span><span class="dot"></span>
                  <span>正在分析问题…</span>
                </div>
              </div>
            </div>
          </template>
          <template v-else>
            <el-avatar
              :size="30"
              src="/ai.png"
              class="art-avatar"
            />
            <div class="art-msg-main">
              <div class="art-msg-head">
                <span class="art-msg-name">AI 助手</span>
                <span class="art-msg-time">{{ msg.time }}</span>
              </div>
              <div v-if="msg.reasoning" class="think-panel think-completed">
                <div class="think-header" @click="toggleReasoning(msg)">
                  <svg class="think-icon" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.8">
                    <circle cx="12" cy="12" r="2.2" fill="currentColor" stroke="none" />
                    <ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(45 12 12)" />
                    <ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(-45 12 12)" />
                  </svg>
                  <span class="think-title">已完成思考</span>
                  <svg class="think-chevron" :class="{ open: isReasoningOpen(msg) }" viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M6 9l6 6 6-6" />
                  </svg>
                </div>
                <div v-if="isReasoningOpen(msg)" class="think-body">
                  <div class="think-timeline">
                    <div v-for="(para, idx) in reasoningParagraphs(msg)" :key="idx" class="think-para">
                      <span v-if="idx === 0" class="think-dot"></span>
                      <div class="think-text">{{ para }}</div>
                    </div>
                  </div>
                </div>
              </div>
              <div class="art-bubble ai">
                <div class="art-msg-content">{{ msg.content }}</div>
              </div>
            </div>
          </template>
        </template>
        <template v-else>
          <div class="art-msg-main user">
            <div class="art-msg-head">
              <span class="art-msg-time">{{ msg.time }}</span>
              <span class="art-msg-name">{{ userName }}</span>
            </div>
            <div class="art-bubble user">
              <div class="art-msg-content">{{ msg.content }}</div>
            </div>
          </div>
          <el-avatar
            :size="30"
            :src="store.user.avatar"
            class="art-avatar"
          />
        </template>
      </div>
    </div>
    <div class="ai-assistant-footer art-assistant-footer">
      <div class="art-input-box">
        <textarea
          class="art-textarea"
          v-model="input"
          placeholder="请输入问题"
          @keyup.enter="sendMessage"
          rows="1"
          @input="autoResize"
        />
        <button class="art-send-btn" @click="sendMessage" :disabled="loading || !input.trim()">
          <el-icon><Top /></el-icon>
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { useStore } from '@/store/user'
import { Top } from '@element-plus/icons-vue'
import { nextTick, onBeforeUnmount } from 'vue'
import dialogueApi from '@/api/ai/dialogue.js'
import { useDetailsStore } from '@/store/details'
export default {
  name: 'AIAssistant',
  components: {
    Top
  },
  setup() {
    const detailsStore = useDetailsStore()
    return {
      detailsStore
    }
  },
  data() {
    const detailsStore = useDetailsStore()
    return {
      store: useStore(),
      input: '',
      messages: [
        {
          id: Date.now(),
          role: 'assistant',
          content: '你好！我是AI助手，我可以帮助你解决编程问题，请随时向我提问。',
          reasoning: '',
          time: new Date().toLocaleTimeString()
        }
      ],
      kb_id: 2,
      loading: false,
      isChatting: false,
      reasoningOpen: {}
    }
  },
  watch: {
    messages: {
      handler(newMessages) {
        this.detailsStore.setMessages(newMessages)
      },
      deep: true
    }
  },
  computed: {
    currentDialogueId() {
      return this.detailsStore.details_id
    },
    userName() {
      return this.store?.user?.username || this.store?.user?.nickname || '我'
    }
  },
  created() {
    // 如果有chat_id，加载历史消息
    // if (this.currentDialogueId) {
    //   this.loadChatHistory()
    // }
  },
  methods: {
    reasoningParagraphs(msg) {
      const text = (msg && msg.reasoning) || ''
      return text
        .split(/\n+/)
        .map((item) => item.trim())
        .filter(Boolean)
    },
    isReasoningOpen(msg) {
      if (!msg) return false
      if (this.reasoningOpen[msg.id] !== undefined) {
        return this.reasoningOpen[msg.id]
      }
      return !msg.content
    },
    toggleReasoning(msg) {
      if (!msg) return
      this.reasoningOpen[msg.id] = !this.isReasoningOpen(msg)
    },
    scrollToBottom() {
      nextTick(() => {
        if (this.$refs.chatListRef) {
          this.$refs.chatListRef.scrollTop = this.$refs.chatListRef.scrollHeight
        }
      })
    },
    async loadChatHistory() {

      dialogueApi.getDetails(this.detailsStore.details_id).then(response => {
        this.setMessages(response.data.messages)
      }).catch(error => {
        
      })
    },
    async consumeAssistantStream(response) {
      const reader = response.body.getReader()
      const decoder = new TextDecoder('utf-8')
      let buffer = ''
      const appendText = (text) => {
        if (!text) return
        const target = this.messages[this.messages.length - 1]
        target.content += text
        this.scrollToBottom()
      }
      const appendReasoning = (text) => {
        if (!text) return
        const target = this.messages[this.messages.length - 1]
        target.reasoning = (target.reasoning || '') + text
        this.scrollToBottom()
      }
      const handleEvent = (eventText) => {
        const dataLines = eventText
          .split('\n')
          .filter((line) => line.startsWith('data:'))
          .map((line) => line.slice(5).trim())
        if (!dataLines.length) return {}
        const dataStr = dataLines.join('\n').trim()
        if (!dataStr) return {}
        if (dataStr === '[DONE]') return { done: true }
        try {
          const parsed = JSON.parse(dataStr)
          if (parsed.error) return { error: String(parsed.error) }
          if (parsed.message && !parsed.choices) return { error: String(parsed.message) }
          const choice = parsed.choices?.[0]
          const delta = choice?.delta || choice?.message || {}
          const reasoning = delta.reasoning_content ?? delta.reasoning ?? ''
          const content = delta.content ?? ''
          if (reasoning || content) return { reasoning, text: content }
        } catch (e) {
          // 非 JSON 的 SSE 数据忽略
        }
        return {}
      }
      const processBuffer = () => {
        let index
        while ((index = buffer.indexOf('\n\n')) !== -1) {
          const eventText = buffer.slice(0, index)
          buffer = buffer.slice(index + 2)
          const result = handleEvent(eventText)
          if (result.error) {
            appendText(`请求失败：${result.error}`)
            return true
          }
          if (result.reasoning) appendReasoning(result.reasoning)
          if (result.text) appendText(result.text)
          if (result.done) return true
        }
        return false
      }
      while (true) {
        const { value, done } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, '\n')
        if (processBuffer()) break
      }
      buffer += decoder.decode().replace(/\r\n/g, '\n')
      if (buffer.trim()) {
        const result = handleEvent(buffer)
        if (result.error) {
          appendText(`请求失败：${result.error}`)
        } else {
          if (result.reasoning) appendReasoning(result.reasoning)
          if (result.text) appendText(result.text)
        }
      }
      const target = this.messages[this.messages.length - 1]
      if (target && !target.content) {
        target.content = '未收到有效回复，请检查后台 FastGPT 配置。'
      }
    },
    autoResize(e) {
      const el = e.target
      el.style.height = 'auto'
      el.style.height = el.scrollHeight + 'px'
    },
    async sendMessage() {
      if (!this.input.trim() || this.loading) return
      this.loading = true
      const userMessage = {
        id: Date.now(),
        role: 'user',
        content: this.input,
        time: new Date().toLocaleTimeString()
      }
      this.messages.push(userMessage)
      this.isChatting = true
      this.scrollToBottom()

      const aiMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: '',
        reasoning: '',
        time: new Date().toLocaleTimeString()
      }
      this.messages.push(aiMessage)
      
      try {
        const whl = this.input
        this.input = ''
        console.log('Current chat_id:', this.detailsStore.details_id)
        const response = await dialogueApi.sendStreamMessage(
          whl, 
          this.store.user.id, 
          this.kb_id, 
          this.detailsStore.details_id
        )
        const chatId = response.headers.get('X-Chat-ID')
        
        if (chatId) {
          this.detailsStore.setDetailsId(chatId)
        }
        await this.consumeAssistantStream(response)
      } catch (error) {
        console.error('发送消息失败:', error)
        const target = this.messages[this.messages.length - 1]
        if (target && target.role === 'assistant' && !target.content) {
          target.content = `请求失败：${error?.message || '请检查后台 FastGPT 配置'}`
        }
      } finally {
        this.loading = false
        this.input = ''
      }
    },
  },
  beforeUnmount() {
    this.detailsStore.clearAll()
  },
}
</script>

<style scoped lang="less">
.ai-assistant {
  width: 100%;
  height: 100%;
  background-color: #fff;
  display: flex;
  flex-direction: column;
  overflow: hidden;

  .ai-assistant-header {
    padding: 10px 16px;
    border-bottom: 1px solid #eee;
    flex-shrink: 0;
    font-size: 20px;
    font-weight: 500;
    color: #333;
    display: flex;
    align-items: center;
    gap: 8px;

    p {
      margin: 0;
      line-height: 1;
    }
  }

  .ai-assistant-content {
    flex: 1;
    overflow-y: auto;
    padding-top: 16px;
    padding-bottom: 16px;
    padding-left: 0px;
    padding-right: 0px;
    background: #fff;
    height: 0;
  }

  .ai-assistant-footer {

    border-top: 1px solid #eee;
    padding: 12px;
    background: #fff;
    flex-shrink: 0;
  }
}

.input-inner {
  display: flex;
  align-items: flex-end;
}

.main-input-simple {
  border: none;
  outline: none;
  width: 100%;
  min-height: 26px;
  max-height: 26px;
  resize: none;
  border-radius: 8px;
  font-size: 14px;
  box-shadow: none;
  margin: 0;
  padding: 8px 12px;
  line-height: 1.5;
  border: 1px solid #dcdfe6;
}

.send-btn {
  margin-left: 10px;
  width: 38px;
  height: 38px;
  background: #409eff;
  color: #fff;
  border: none;
  border-radius: 50%;
  font-size: 20px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;

  &:disabled {
    background: #e5e6eb;
    color: #bbb;
    cursor: not-allowed;
  }

  &:not(:disabled):hover {
    background: #1876d1;
  }
}

.msg-row {
  display: flex;
  align-items: flex-start;
  margin-bottom: 16px;
  padding: 10px;
}

.msg-row.assistant {
  align-items: flex-start;
}

.msg-row.user {
  flex-direction: row-reverse;
  align-items: flex-start;
}

.avatar-left, .avatar-right {
  margin: 0 8px;
  flex-shrink: 0;
}

.msg-bubble {
  max-width: 60%;
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  word-break: break-all;
  margin-top: 0;
}

.msg-bubble.assistant {
  background: #f5f6fa;
  color: #333;
  border-top-left-radius: 4px;
}

.msg-bubble.user {
  background: #409eff;
  color: #fff;
  border-top-right-radius: 4px;
}

.msg-content {
  line-height: 1.5;
}

.msg-meta {
  margin-top: 4px;
  font-size: 12px;
  color: #999;
}

.msg-bubble.user .msg-meta {
  color: rgba(255, 255, 255, 0.8);
}

// 保持原有的响应式样式
.ai-assistant.sidebar-mode {
  width: 60px;
  padding-top: 0;
  .ai-assistant-header,
  .ai-assistant-content {
    display: none;
  }
  .ai-assistant-footer {
    height: 100vh;
    background: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    .input-wrapper {
      display: none;
    }
    &::after {
      content: '\f0e6';
      font-family: 'FontAwesome';
      font-size: 28px;
      color: #409eff;
      display: block;
    }
  }
}

@media (max-width: 400px) {
  .ai-assistant {
    min-width: 60px;
    max-width: 60px;
    width: 60px !important;
    padding-top: 0;
    .ai-assistant-header,
    .ai-assistant-content {
      display: none;
    }
    .ai-assistant-footer {
      height: 100vh;
      background: #fff;
      display: flex;
      align-items: center;
      justify-content: center;
      .input-wrapper {
        display: none;
      }
      &::after {
        content: '\f0e6';
        font-family: 'FontAwesome';
        font-size: 28px;
        color: #409eff;
        display: block;
      }
    }
  }
}
.msg-reasoning {
  margin-bottom: 8px;
  padding: 8px 10px;
  border-left: 3px solid #c6d4f0;
  background: rgba(64, 158, 255, 0.06);
  border-radius: 6px;
}
.reasoning-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #6b7a99;
  margin-bottom: 4px;
}
.reasoning-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #409eff;
  animation: reasoning-pulse 1.2s infinite ease-in-out;
}
.reasoning-body {
  max-height: 150px;
  overflow-y: auto;
  font-size: 12px;
  line-height: 1.6;
  color: #7c8799;
  white-space: pre-wrap;
  word-break: break-word;
}
.msg-content {
  white-space: pre-wrap;
}
.msg-thinking {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #8a94a6;
}
.msg-thinking .dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #409eff;
  animation: thinking-bounce 1.2s infinite ease-in-out;
}
.msg-thinking .dot:nth-child(2) {
  animation-delay: 0.15s;
}
.msg-thinking .dot:nth-child(3) {
  animation-delay: 0.3s;
}
.msg-thinking span:last-child {
  margin-left: 4px;
}
@keyframes reasoning-pulse {
  0%, 100% { opacity: 0.35; transform: scale(0.85); }
  50% { opacity: 1; transform: scale(1.1); }
}
@keyframes thinking-bounce {
  0%, 80%, 100% { opacity: 0.25; transform: translateY(0); }
  40% { opacity: 1; transform: translateY(-3px); }
}

/* ============ Art Design Chat 样式（做题页侧栏） ============ */
.ai-assistant {
  background: #fff !important;
}
.ai-assistant .ai-assistant-header {
  height: 46px;
  padding: 0 14px !important;
  background: #fff;
  border-bottom: 1px solid #f0f1f3 !important;
  font-size: 14px !important;
  font-weight: 500;
  color: #1f2329;
  box-sizing: border-box;
}
.ai-assistant .ai-assistant-content.art-assistant-list {
  padding: 16px 12px 8px !important;
  background: #fff !important;
}
.art-msg-row {
  display: flex;
  align-items: flex-start;
  margin-bottom: 18px;
  gap: 8px;
}
.art-msg-row.user {
  justify-content: flex-end;
}
.art-avatar {
  flex-shrink: 0;
  background: #f5f6f8;
}
.art-msg-main {
  max-width: 85%;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  min-width: 0;
}
.art-msg-main.user {
  align-items: flex-end;
}
.art-msg-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 5px;
  line-height: 1;
}
.art-msg-name {
  font-size: 12px;
  font-weight: 500;
  color: #1f2329;
}
.art-msg-time {
  font-size: 11px;
  color: #a0a3a9;
}
.art-bubble {
  padding: 8px 11px;
  border-radius: 6px;
  font-size: 13px;
  line-height: 1.65;
  color: #1f2329;
  word-break: break-word;
  box-sizing: border-box;
}
.art-bubble.ai {
  background: #f4f5f7;
}
.art-bubble.user {
  background: #dcebff;
  color: #1f2329;
}
.art-msg-content {
  white-space: pre-wrap;
  line-height: 1.65;
}
.art-reasoning {
  margin-bottom: 6px;
  padding: 5px 8px;
  border-left: 2px solid #c9d3e3;
  background: rgba(255, 255, 255, 0.55);
  border-radius: 4px;
}
.art-reasoning-title {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  color: #8c919b;
  margin-bottom: 3px;
}
.art-reasoning-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #6b9ef5;
  animation: reasoning-pulse 1.2s infinite ease-in-out;
}
.art-reasoning-body {
  max-height: 110px;
  overflow-y: auto;
  font-size: 11px;
  line-height: 1.55;
  color: #9aa0aa;
  white-space: pre-wrap;
  word-break: break-word;
}
.art-thinking {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #8c919b;
  padding: 2px 0;
}
.art-thinking .dot {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: #8fb8ff;
  animation: thinking-bounce 1.2s infinite ease-in-out;
}
.art-thinking .dot:nth-child(2) {
  animation-delay: 0.15s;
}
.art-thinking .dot:nth-child(3) {
  animation-delay: 0.3s;
}
.art-thinking span:last-child {
  margin-left: 4px;
}
.ai-assistant .ai-assistant-footer.art-assistant-footer {
  padding: 10px 12px 12px !important;
  background: #fff !important;
  border-top: 1px solid #f0f1f3 !important;
}
.art-input-box {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  padding: 7px 8px 7px 10px;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.art-input-box:focus-within {
  border-color: #b9d6ff;
  box-shadow: 0 2px 10px rgba(59, 130, 246, 0.1);
}
.art-textarea {
  flex: 1;
  width: 100%;
  min-height: 22px;
  max-height: 100px;
  resize: none;
  border: none;
  outline: none;
  background: transparent;
  font-size: 13px;
  line-height: 1.55;
  color: #1f2329;
  font-family: inherit;
  padding: 1px 0;
  box-sizing: border-box;
}
.art-textarea::placeholder {
  color: #b3b7bf;
}
.art-send-btn {
  flex-shrink: 0;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: #2f6fed;
  color: #fff;
  cursor: pointer;
  transition: background 0.2s, opacity 0.2s;
}
.art-send-btn:hover:not(:disabled) {
  background: #235bd0;
}
.art-send-btn:disabled {
  background: #dbe3f2;
  color: #fff;
  cursor: not-allowed;
}
@keyframes reasoning-pulse {
  0%, 100% { opacity: 0.35; transform: scale(0.85); }
  50% { opacity: 1; transform: scale(1.1); }
}
@keyframes thinking-bounce {
  0%, 80%, 100% { opacity: 0.25; transform: translateY(0); }
  40% { opacity: 1; transform: translateY(-3px); }
}

/* ============ 思考过程（正在思考） ============ */
.think-panel {
  width: 100%;
  box-sizing: border-box;
}
.think-standalone {
  padding: 2px 6px 4px;
}
.think-completed {
  margin: 0 0 6px;
}
.think-header {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 2px 0;
  cursor: pointer;
  user-select: none;
  line-height: 1;
}
.think-icon {
  color: #3b82f6;
  flex-shrink: 0;
}
.think-title {
  font-size: 13px;
  font-weight: 500;
  color: #2f3542;
}
.think-completed .think-title {
  font-size: 12px;
  color: #8c919b;
  font-weight: 400;
}
.think-completed .think-icon {
  color: #a8b4c8;
}
.think-chevron {
  color: #a0a3a9;
  transform: rotate(-90deg);
  transition: transform 0.2s;
  flex-shrink: 0;
}
.think-chevron.open {
  transform: rotate(0deg);
}
.think-body {
  margin-top: 10px;
}
.think-completed .think-body {
  margin-top: 8px;
}
.think-timeline {
  position: relative;
  margin-left: 7px;
  padding-left: 13px;
  border-left: 1px solid #e8eaee;
}
.think-para {
  position: relative;
  margin-bottom: 10px;
}
.think-para:last-child {
  margin-bottom: 0;
}
.think-dot {
  position: absolute;
  left: -16px;
  top: 6px;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #3b82f6;
  box-shadow: 0 0 0 2px #fff;
}
.think-text {
  font-size: 13px;
  line-height: 1.8;
  color: #8f939b;
  white-space: pre-wrap;
  word-break: break-word;
}
.think-text.is-latest {
  color: #aab0b8;
}
.think-completed .think-text {
  font-size: 12px;
  line-height: 1.7;
}
.think-waiting {
  display: flex;
  align-items: center;
  gap: 4px;
  padding-left: 2px;
  font-size: 12px;
  color: #9aa0aa;
}
.think-waiting .dot {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: #8fb8ff;
  animation: thinking-bounce 1.2s infinite ease-in-out;
}
.think-waiting .dot:nth-child(2) {
  animation-delay: 0.15s;
}
.think-waiting .dot:nth-child(3) {
  animation-delay: 0.3s;
}
.think-waiting span:last-child {
  margin-left: 4px;
}
</style>