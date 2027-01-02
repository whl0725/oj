<template>
  <div class="art-chat-page">
    <template v-if="!aiStore.currentDialogueId">
      <div class="art-start-center">
        <el-avatar :size="54" src="/ai.png" class="art-start-avatar" />
        <h1 class="art-start-title">您好，有什么我能帮你的吗？</h1>
        <div class="art-start-input">
          <textarea
            class="art-textarea"
            v-model="input"
            placeholder="请输入您的问题"
            @keyup.enter="send_Initialization"
            rows="2"
            @input="autoResize"
          />
          <button
            class="art-send-btn"
            @click="send_Initialization"
            :disabled="loading || !input.trim()"
          >
            <el-icon><Top /></el-icon>
          </button>
        </div>
      </div>
    </template>
    <template v-else>
      <div class="art-chat-area">
        <div class="art-chat-list" ref="chatListRef">
          <div v-for="msg in messages" :key="msg.id" :class="['art-msg-row', msg.role]">
            <template v-if="msg.role === 'assistant'">
              <!-- AI 尚未回答：只展示思考过程 -->
              <template v-if="!msg.content && (msg.reasoning || loading)">
                <div class="think-panel think-standalone">
                  <div class="think-header" @click="toggleReasoning(msg)">
                    <svg class="think-icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8">
                      <circle cx="12" cy="12" r="2.2" fill="currentColor" stroke="none" />
                      <ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(45 12 12)" />
                      <ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(-45 12 12)" />
                    </svg>
                    <span class="think-title">正在思考</span>
                    <svg class="think-chevron" :class="{ open: isReasoningOpen(msg) }" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2">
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
                <el-avatar :size="36" src="/ai.png" class="art-avatar" />
                <div class="art-msg-main">
                  <div class="art-msg-head">
                    <span class="art-msg-name">AI 助手</span>
                    <span class="art-msg-time">{{ msg.time }}</span>
                  </div>
                  <div v-if="msg.reasoning" class="think-panel think-completed">
                    <div class="think-header" @click="toggleReasoning(msg)">
                      <svg class="think-icon" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8">
                        <circle cx="12" cy="12" r="2.2" fill="currentColor" stroke="none" />
                        <ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(45 12 12)" />
                        <ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(-45 12 12)" />
                      </svg>
                      <span class="think-title">已完成思考</span>
                      <svg class="think-chevron" :class="{ open: isReasoningOpen(msg) }" viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2">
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
              <el-avatar :size="36" :src="store.user.avatar" class="art-avatar" />
            </template>
          </div>
        </div>
        <div class="art-chat-footer">
          <div class="art-input-box">
            <textarea
              class="art-textarea"
              v-model="input"
              placeholder="发消息…"
              @keyup.enter="send"
              rows="1"
              @input="autoResize"
            />
            <button class="art-send-btn" @click="send" :disabled="loading || !input.trim()">
              <el-icon><Top /></el-icon>
            </button>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script>
import { nextTick } from 'vue'
import { useStore } from '@/store/user.js'
import { Top } from '@element-plus/icons-vue'
import dialogueApi from '@/api/ai/dialogue.js'
import { useAiStore } from '@/store/ai'

export default {
  components: {
    Top
  },
  setup() {
    const store = useStore()
    const aiStore = useAiStore()
    return {
      store,
      aiStore
    }
  },
  data() {
    return {
      input: '',
      messages: [],
      isChatting: false,
      loading: false,
      kb_id: 1,
      reasoningOpen: {},
    }
  },
  computed: {
    currentDialogueId() {
      return this.aiStore.currentDialogueId
    },
    userName() {
      return this.store?.user?.username || this.store?.user?.nickname || '我'
    }
  },
  created() {
    // 如果有chat_id，加载历史消息
    if (this.currentDialogueId) {
      this.loadChatHistory()
    }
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
    setMessages(messages) {
      if (messages) {
        this.messages = messages.map(msg => ({
          id: Date.now() + Math.random(),
          role: msg.role,
          content: msg.content,
          reasoning: msg.reasoning || '',
          time: new Date(msg.timestamp).toLocaleTimeString()
        }))
        this.isChatting = true
        this.scrollToBottom()
      }
    },
    async loadChatHistory() {
      dialogueApi.getDetails(this.aiStore.currentDialogueId).then(response => {
        this.setMessages(response.data.messages)
      }).catch(error => {
        
      })
    },
    async consumeAssistantStream(response) {
      const reader = response.body.getReader()
      const decoder = new TextDecoder('utf-8')
      let buffer = ''
      const lastMessage = () => this.messages[this.messages.length - 1]
      const appendText = (text) => {
        if (!text) return
        const target = lastMessage()
        target.content += text
        this.scrollToBottom()
      }
      const appendReasoning = (text) => {
        if (!text) return
        const target = lastMessage()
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
      const target = lastMessage()
      if (target && !target.content) {
        target.content = '未收到有效回复，请检查后台 FastGPT 配置。'
      }
    },
    async send_Initialization (){
      if (!this.input.trim() || this.loading) return
      this.loading = true
      const chat_id = ""
      this.aiStore.currentDialogueId = 1
      
      // 立即添加用户消息到对话区
      const userMessage = {
        id: Date.now(),
        role: 'user',
        content: this.input,
        time: new Date().toLocaleTimeString()
      }
      this.messages.push(userMessage)
      this.isChatting = true
      this.scrollToBottom()

      // 立即添加 AI 消息占位到对话区
      const aiMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: '',
        reasoning: '',
        time: new Date().toLocaleTimeString()
      }
      this.messages.push(aiMessage)
      this.scrollToBottom()

      try {
        const whl = this.input
        this.input = ''
        const response = await dialogueApi.sendStreamMessage(
          whl, 
          this.store.user.id, 
          this.kb_id, 
          chat_id
        )
        const chatId = response.headers.get('X-Chat-ID')
        
        if (chatId) {
          this.aiStore.setCurrentDialogueId(chatId)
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
    async send() {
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
        
        console.log('Current chat_id:', this.currentDialogueId)
        const response = await dialogueApi.sendStreamMessage(
          whl, 
          this.store.user.id, 
          this.kb_id, 
          this.currentDialogueId
        )
        const chatId = response.headers.get('X-Chat-ID')
        
        if (chatId) {
          this.aiStore.setCurrentDialogueId(chatId)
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
    scrollToBottom() {
      nextTick(() => {
        if (this.$refs.chatListRef) {
          this.$refs.chatListRef.scrollTop = this.$refs.chatListRef.scrollHeight
        }
      })
    },
    autoResize(e) {
      const el = e.target
      el.style.height = 'auto'
      el.style.height = el.scrollHeight + 'px'
    },
    handleAvatarError() {
      // 处理头像加载错误
    }
  }
}
</script>

<style lang="less" scoped>
@import '@/assets/less/ai.less';
.simple-input-card {
  background: #fff !important;
  border: 1px solid #e5e6eb;
  border-radius: 16px;
  box-shadow: none;
  //padding: 18px 18px 12px 18px;
}
.main-input {
  background: #fff !important;
  border: none;
  outline: none;
  width: 100%;
  min-height: 50px;
  max-height: 200px;
  resize: none;
  border-radius: 8px;
  font-size: 17px;
  box-shadow: none;
  margin: 0;
  padding: 0;
  line-height: 1.7;
}
.main-input-simple {
    //background: #fff !important;
  border: none;
  outline: none;
  width: 100%;
  min-height: 50px;
  max-height: 100px;
  resize: none;
  border-radius: 8px;
  font-size: 17px;
  box-shadow: none;
  margin: 0;
  padding: 0;
  line-height: 1.7;
}
.chat-area {
  padding-left: 5px;
  padding-right: 5px;
    height: 700px;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.chat-msg-list {
    height: 700px;
  flex: 1;
  overflow-y: auto;
}

.chat-input-card {
  //background: #fff;
  //border: 1px solid #e5e6eb;
  border-radius: 16px;
  box-shadow: none;
  padding: 18px 18px 12px 18px;
  margin-top: 0;
  // 不要 position: absolute;
}

.input-inner {
  display: flex;
  align-items: flex-end;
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
}
.send-btn:disabled {
  background: #e5e6eb;
  color: #bbb;
  cursor: not-allowed;
}
.send-btn:not(:disabled):hover {
  background: #1876d1;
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
  border-radius: 16px;
  background: #f5f6fa;
  font-size: 16px;
  word-break: break-all;
  margin-top: 0;
}
.msg-bubble.assistant {
  background: #f5f6fa;
  color: #333;
  border-top-left-radius: 0;
}
.msg-bubble.user {
  background: #409eff;
  color: #fff;
  border-top-right-radius: 0;
}
.msg-content {
  line-height: 1.5;
  white-space: pre-wrap;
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
.msg-meta {
  margin-top: 4px;
  font-size: 12px;
  color: #999;
}
.msg-bubble.user .msg-meta {
  color: rgba(255, 255, 255, 0.8);
}

/* ============ Art Design Chat 样式 ============ */
.art-chat-page {
  flex: 1;
  min-width: 0;
  height: 100%;
  background: #fff;
  border: 1px solid #f0f1f3;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-sizing: border-box;
}

.art-start-center {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 0 24px 60px;
}

.art-start-avatar {
  margin-bottom: 16px;
  background: #f5f6f8;
}

.art-start-title {
  margin: 0 0 28px;
  font-size: 26px;
  font-weight: 500;
  color: #1f2329;
  letter-spacing: 0.2px;
}

.art-start-input {
  width: 100%;
  max-width: 640px;
  display: flex;
  align-items: flex-end;
  gap: 10px;
  padding: 12px 14px;
  box-sizing: border-box;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(31, 35, 41, 0.04);
  transition: border-color 0.2s, box-shadow 0.2s;
}

.art-start-input:focus-within,
.art-input-box:focus-within {
  border-color: #b9d6ff;
  box-shadow: 0 2px 12px rgba(59, 130, 246, 0.1);
}

.art-chat-area {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.art-chat-list {
  flex: 1;
  overflow-y: auto;
  padding: 28px 32px 12px;
  scroll-behavior: smooth;
}

.art-chat-list::-webkit-scrollbar {
  width: 6px;
}

.art-chat-list::-webkit-scrollbar-thumb {
  background: #e5e7eb;
  border-radius: 6px;
}

.art-msg-row {
  display: flex;
  align-items: flex-start;
  margin-bottom: 28px;
  gap: 10px;
}

.art-msg-row.user {
  justify-content: flex-end;
}

.art-avatar {
  flex-shrink: 0;
  background: #f5f6f8;
}

.art-msg-main {
  max-width: 68%;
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
  gap: 8px;
  margin-bottom: 6px;
  line-height: 1;
}

.art-msg-name {
  font-size: 12px;
  font-weight: 500;
  color: #1f2329;
}

.art-msg-time {
  font-size: 12px;
  color: #a0a3a9;
}

.art-bubble {
  padding: 10px 14px;
  border-radius: 6px;
  font-size: 14px;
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
  margin-bottom: 8px;
  padding: 6px 10px;
  border-left: 2px solid #c9d3e3;
  background: rgba(255, 255, 255, 0.55);
  border-radius: 4px;
}

.art-reasoning-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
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
  max-height: 140px;
  overflow-y: auto;
  font-size: 12px;
  line-height: 1.6;
  color: #9aa0aa;
  white-space: pre-wrap;
  word-break: break-word;
}

.art-thinking {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #8c919b;
  padding: 2px 0;
}

.art-thinking .dot {
  width: 5px;
  height: 5px;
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

.art-chat-footer {
  flex-shrink: 0;
  padding: 12px 32px 20px;
  background: #fff;
}

.art-input-box {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  padding: 10px 12px;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(31, 35, 41, 0.04);
  transition: border-color 0.2s, box-shadow 0.2s;
}

.art-textarea {
  flex: 1;
  width: 100%;
  min-height: 24px;
  max-height: 130px;
  resize: none;
  border: none;
  outline: none;
  background: transparent;
  font-size: 14px;
  line-height: 1.6;
  color: #1f2329;
  font-family: inherit;
  padding: 2px 0;
  box-sizing: border-box;
}

.art-textarea::placeholder {
  color: #b3b7bf;
}

.art-send-btn {
  flex-shrink: 0;
  width: 34px;
  height: 34px;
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
  max-width: 760px;
  padding: 2px 0 4px;
}
.think-completed {
  margin: 0 0 8px;
}
.think-header {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 2px 2px 2px 0;
  cursor: pointer;
  user-select: none;
  line-height: 1;
}
.think-icon {
  color: #3b82f6;
  flex-shrink: 0;
}
.think-title {
  font-size: 14px;
  font-weight: 500;
  color: #2f3542;
}
.think-completed .think-title {
  font-size: 13px;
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
  margin-top: 14px;
}
.think-completed .think-body {
  margin-top: 10px;
}
.think-timeline {
  position: relative;
  margin-left: 8px;
  padding-left: 16px;
  border-left: 1px solid #e8eaee;
}
.think-para {
  position: relative;
  margin-bottom: 14px;
}
.think-para:last-child {
  margin-bottom: 0;
}
.think-dot {
  position: absolute;
  left: -20px;
  top: 7px;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #3b82f6;
  box-shadow: 0 0 0 2px #fff;
}
.think-text {
  font-size: 14px;
  line-height: 1.85;
  color: #8f939b;
  white-space: pre-wrap;
  word-break: break-word;
}
.think-text.is-latest {
  color: #aab0b8;
}
.think-completed .think-text {
  font-size: 13px;
  line-height: 1.75;
}
.think-waiting {
  display: flex;
  align-items: center;
  gap: 4px;
  padding-left: 2px;
  font-size: 13px;
  color: #9aa0aa;
}
.think-waiting .dot {
  width: 5px;
  height: 5px;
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
