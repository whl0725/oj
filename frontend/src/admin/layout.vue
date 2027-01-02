<template>
  <div class="admin-layout">
    <!-- 侧边栏 -->
    <aside class="sidebar">
      <div class="sidebar-logo">
        <span class="logo-text">WHLOJ</span>
      </div>

      <nav class="sidebar-menu">
        <ul
          v-for="group in menuGroups"
          :key="group.key"
          class="menu-list"
          :class="group.key === 'main' ? 'menu-list--top' : 'menu-list--secondary'"
        >
          <li v-for="item in group.items" :key="item.label" class="menu-entry">
            <div
              class="menu-item"
              :class="{ active: isItemActive(item) }"
              @click="handleMenuClick(item)"
            >
              <span class="menu-label">{{ item.label }}</span>
              <el-icon v-if="item.children" class="menu-caret" :class="{ 'menu-caret--open': isOpen(item.label) }">
                <ArrowDown />
              </el-icon>
            </div>
            <ul v-if="item.children && isOpen(item.label)" class="submenu">
              <li
                v-for="child in item.children"
                :key="child.label"
                class="submenu-item"
                :class="{ active: activeMenu === child.label }"
                @click="handleChildClick(child)"
              >
                {{ child.label }}
              </li>
            </ul>
          </li>
        </ul>
      </nav>
    </aside>

    <!-- 右侧主区域 -->
    <div class="main">
      <header class="topbar">
        <div class="topbar-left">
          <el-icon class="topbar-grid"><Grid /></el-icon>
          <span class="crumb-muted">后台管理</span>
          <span class="crumb-sep">/</span>
          <span class="crumb-active">{{ pageTitle }}</span>
        </div>

        <div class="topbar-right">
          <el-dropdown trigger="hover" @command="handleUserCommand">
            <div class="topbar-user">
              <el-avatar :size="34" :src="avatarFailed ? '' : avatarUrl" class="topbar-avatar" @error="handleAvatarError">
                {{ avatarText }}
              </el-avatar>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出管理</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <!-- 动态页签 -->
      <div class="tags-bar">
        <div class="tags-bar-list">
          <div
            v-for="tag in visitedTags"
            :key="tag.path"
            class="visited-tag"
            :class="{ active: $route.path === tag.path }"
            title="点击切换，双击重命名"
            @click="goTag(tag)"
            @dblclick="renameTag(tag)"
          >
            <span class="visited-tag-label">{{ tag.title }}</span>
            <span
              v-if="tag.path !== '/admin'"
              class="visited-tag-close"
              title="移除"
              @click.stop="closeTag(tag)"
            >×</span>
          </div>
        </div>
      </div>

      <div class="content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown, Grid } from '@element-plus/icons-vue'
import { useStore } from '@/store/user'

const VISITED_TAGS_KEY = 'admin_visited_tags'
const DASHBOARD_TAG = { path: '/admin', title: '仪表盘' }

const loadVisitedTags = () => {
  let list = []
  try {
    const saved = JSON.parse(localStorage.getItem(VISITED_TAGS_KEY) || '[]')
    if (Array.isArray(saved)) {
      list = saved.filter((tag) => tag && tag.path && tag.title && tag.path !== '/admin')
    }
  } catch (error) {
    // 忽略损坏的本地记录
  }
  return [{ ...DASHBOARD_TAG }, ...list]
}

const MAIN_MENUS = [
  { label: '仪表盘', to: '/admin' },
  { label: '首页', to: '/admin/home/announcements', module: 'announcement' },
  { label: '比赛中心', to: '/admin/competition', module: 'competition' },
  {
    label: '题目中心',
    children: [
      { label: '题目列表', to: '/admin/problems', module: 'problem' },
      { label: '标签列表', to: '/admin/problem/tags', module: 'problem' },
      { label: '用例列表', to: '/admin/problem/testcases', module: 'problem' }
    ]
  }
]

const SECONDARY_MENUS = [
  {
    label: '用户中心',
    children: [
      { label: '用户列表', to: '/admin/users', module: 'user' },
      { label: '权限列表', to: '/admin/permissions', superOnly: true }
    ]
  },
  { label: '自学习模块', to: '/admin/self-learning', module: 'self_learning' },
  { label: '判题机', to: '/admin/judgers', module: 'judger' },
  { label: 'AI配置', to: '/admin/ai/config', module: 'ai_config' },
  { label: '留言模块', to: '/admin/messages', module: 'message' }
]

const ALL_MENUS = [...MAIN_MENUS, ...SECONDARY_MENUS]

export default {
  name: 'AdminLayout',
  components: {
    ArrowDown,
    Grid
  },
  data() {
    return {
      activeMenu: '仪表盘',
      openMenus: ['首页'],
      visitedTags: loadVisitedTags(),
      avatarFailed: false
    }
  },
  computed: {
    pageTitle() {
      return this.$route.meta.title || '仪表盘'
    },
    userStore() {
      return useStore()
    },
    avatarUrl() {
      const avatar = this.userStore.user.avatar || ''
      if (!avatar) return ''
      if (/^https?:\/\//.test(avatar)) return avatar
      return `http://localhost:8000${avatar}`
    },
    avatarText() {
      const name = this.userStore.user.username || '管'
      return name.charAt(0).toUpperCase()
    },
    mainMenus() {
      return MAIN_MENUS
        .map((item) => item.children
          ? { ...item, children: item.children.filter((child) => this.canView(child)) }
          : item)
        .filter((item) => item.children ? item.children.length > 0 : this.canView(item))
    },
    secondaryMenus() {
      return SECONDARY_MENUS
        .map((item) => item.children
          ? { ...item, children: item.children.filter((child) => this.canView(child)) }
          : item)
        .filter((item) => item.children ? item.children.length > 0 : this.canView(item))
    },
    menuGroups() {
      return [
        { key: 'main', items: this.mainMenus },
        { key: 'secondary', items: this.secondaryMenus }
      ].filter((group) => group.items.length > 0)
    }
  },
  watch: {
    // 根据当前路由同步高亮菜单与展开的父级菜单
    '$route.path': {
      handler(path) {
        const leaves = []
        ALL_MENUS.forEach((item) => {
          if (item.children) {
            item.children.forEach((child) => leaves.push({ ...child, parent: item.label }))
          } else {
            leaves.push(item)
          }
        })
        // 取匹配到的最长路径，避免 /admin 抢走 /admin/home/announcements 的高亮
        const matched = leaves
          .filter((item) => item.to && (path === item.to || path.startsWith(item.to + '/')))
          .sort((a, b) => b.to.length - a.to.length)[0]
        if (matched) {
          this.activeMenu = matched.label
          if (matched.parent && !this.openMenus.includes(matched.parent)) {
            this.openMenus.push(matched.parent)
          }
        }
        this.recordVisitedTag(path)
      },
      immediate: true
    }
  },
  methods: {
    // 是否拥有查看该菜单对应模块的权限
    canView(item) {
      if (item.superOnly) return this.userStore.permissions.is_super_admin
      if (!item.module) return true
      return this.userStore.hasPerm(item.module, 'view')
    },
    isOpen(label) {
      return this.openMenus.includes(label)
    },
    isItemActive(item) {
      if (item.children) {
        return item.children.some((child) => this.activeMenu === child.label)
      }
      return this.activeMenu === item.label
    },
    handleMenuClick(item) {
      if (item.children) {
        const index = this.openMenus.indexOf(item.label)
        if (index === -1) {
          this.openMenus.push(item.label)
        } else {
          this.openMenus.splice(index, 1)
        }
        return
      }
      this.activeMenu = item.label
      if (item.to) this.$router.push(item.to)
    },
    handleChildClick(child) {
      this.activeMenu = child.label
      if (child.to) this.$router.push(child.to)
    },
    handleAvatarError() {
      this.avatarFailed = true
    },
    handleUserCommand(command) {
      if (command !== 'logout') return
      this.userStore.logout()
      localStorage.removeItem('user')
      this.$router.push('/')
      ElMessage({
        message: '已退出管理',
        type: 'success',
        duration: 2000
      })
    },
    saveVisitedTags() {
      localStorage.setItem(VISITED_TAGS_KEY, JSON.stringify(this.visitedTags))
    },
    // 记录当前点击进入的路由页签
    recordVisitedTag(path) {
      const title = this.$route.meta && this.$route.meta.title
      if (!title || !path.startsWith('/admin')) return
      const exists = this.visitedTags.find((tag) => tag.path === path)
      if (exists) return
      this.visitedTags.push({ path, title })
      // 仅保留最近 15 条记录（仪表盘固定保留）
      if (this.visitedTags.length > 15) {
        const removeIndex = this.visitedTags.findIndex((tag) => tag.path !== '/admin')
        if (removeIndex !== -1) this.visitedTags.splice(removeIndex, 1)
      }
      this.saveVisitedTags()
    },
    goTag(tag) {
      if (this.$route.path !== tag.path) {
        this.$router.push(tag.path)
      }
    },
    closeTag(tag) {
      // 仪表盘页签固定保留，不可删除
      if (tag.path === '/admin') return
      const index = this.visitedTags.findIndex((item) => item.path === tag.path)
      if (index === -1) return
      const wasActive = this.$route.path === tag.path
      this.visitedTags.splice(index, 1)
      this.saveVisitedTags()
      if (wasActive) {
        const next = this.visitedTags[Math.min(index, this.visitedTags.length - 1)]
        this.$router.push(next ? next.path : '/admin')
      }
    },
    async renameTag(tag) {
      let title = ''
      try {
        const { value } = await ElMessageBox.prompt('请输入新的页签名称', '重命名页签', {
          confirmButtonText: '保存',
          cancelButtonText: '取消',
          inputValue: tag.title,
          inputValidator: (input) => {
            const text = (input || '').trim()
            if (!text) return '名称不能为空'
            if (text.length > 20) return '名称最多 20 个字符'
            return true
          }
        })
        title = value.trim()
      } catch (error) {
        return
      }
      if (!title || title === tag.title) return
      tag.title = title
      this.saveVisitedTags()
    }
  }
}
</script>

<style scoped>
.admin-layout {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  display: flex;
  background-color: #f5f7fa;
  font-family: 'PingFang SC', 'Microsoft YaHei', system-ui, -apple-system, sans-serif;
  color: #1f2430;
  overflow: hidden;
}

/* 隐藏滚动条但保留滚轮滚动 */
.sidebar,
.content {
  scrollbar-width: none;
  -ms-overflow-style: none;
}

.sidebar::-webkit-scrollbar,
.content::-webkit-scrollbar {
  display: none;
  width: 0;
  height: 0;
}

/* ---------------- 侧边栏 ---------------- */
.sidebar {
  width: 224px;
  flex-shrink: 0;
  background-color: #fff;
  border-right: 1px solid #eef0f5;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}

.sidebar-logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px 20px 0;
  box-sizing: border-box;
  flex-shrink: 0;
}

.logo-icon {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  background: linear-gradient(135deg, #6d8bff, #4f7cff);
  color: #fff;
  font-size: 16px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-text {
  font-size: 23px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.sidebar-menu {
  padding: 4px 12px 24px;
}

/* 访问记录页签（右侧顶部导航栏下方） */
.tags-bar {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  padding: 14px 20px 0;
  background-color: transparent;
}

.tags-bar-list {
  flex: 1;
  min-width: 0;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.visited-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  max-width: 100%;
  padding: 6px 12px;
  border-radius: 8px;
  border: 1px solid #e5e9f0;
  background-color: #fff;
  font-size: 14px;
  color: #6b7280;
  cursor: pointer;
  transition: color 0.2s, border-color 0.2s;
}

.visited-tag:hover {
  color: #1f2430;
  border-color: #d7dce5;
}

.visited-tag.active {
  color: #1f2430;
  border-color: #9aa1ac;
  font-weight: 600;
}

.visited-tag-label {
  max-width: 160px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.visited-tag-close {
  flex-shrink: 0;
  width: 18px;
  height: 18px;
  line-height: 17px;
  text-align: center;
  border-radius: 50%;
  font-size: 14px;
  color: #9aa1ac;
}

.visited-tag-close:hover {
  color: #fff;
  background-color: #ef4444;
}

.menu-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.menu-list--top {
  margin-top: 22px;
}

.menu-list--secondary {
  margin-top: 4px;
}

.menu-list--secondary .menu-item {
  font-size: 18px;
  font-weight: 500;
  color: #111827;
}

.menu-list--secondary .menu-item.active {
  color: #000000;
  font-weight: 500;
}

.menu-item {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 46px;
  padding: 0 12px;
  border-radius: 8px;
  font-size: 18px;
  font-weight: 500;
  line-height: 1;
  color: #111827;
  cursor: pointer;
  transition: background-color 0.2s, color 0.2s;
}

.menu-item:hover {
  background-color: #f5f7fb;
  color: #1f2430;
}

.menu-item.active {
  background-color: transparent;
  color: #000000;
  font-weight: 500;
}

.menu-label {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.menu-entry {
  list-style: none;
}

.menu-caret {
  position: absolute;
  top: 50%;
  right: 12px;
  transform: translateY(-50%);
  font-size: 12px;
  color: #9aa1ac;
  transition: transform 0.2s;
}

.menu-caret--open {
  transform: translateY(-50%) rotate(180deg);
}

/* 子菜单 */
.submenu {
  list-style: none;
  margin: 4px 0 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.submenu-item {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 40px;
  padding: 0 12px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 400;
  line-height: 1;
  color: #6b7280;
  background: transparent;
  cursor: pointer;
  transition: color 0.2s;
}

.submenu-item:hover {
  color: #1f2430;
}

.submenu-item.active {
  color: #1f2430;
  background-color: transparent;
  font-weight: 400;
}

/* ---------------- 顶部栏 ---------------- */
.main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.topbar {
  height: 60px;
  flex-shrink: 0;
  background-color: #fff;
  border-bottom: 1px solid #eef0f5;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.topbar-left {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.topbar-grid {
  color: #4b5563;
  margin-right: 6px;
}

.crumb-muted {
  color: #8a919e;
}

.crumb-sep {
  color: #d1d5db;
}

.crumb-active {
  color: #1f2430;
  font-weight: 500;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.topbar-user {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.topbar-avatar {
  margin-left: 6px;
  background-color: #4f7cff;
  color: #fff;
  font-size: 14px;
  font-weight: 600;
}

/* ---------------- 内容区 ---------------- */
.content {
  flex: 1;
  overflow-y: auto;
  padding: 18px 20px 24px;
}

.content :deep(.el-table .el-table__body .cell) {
  color: #1f2430;
}

@media (max-width: 640px) {
  .sidebar {
    display: none;
  }
}
</style>