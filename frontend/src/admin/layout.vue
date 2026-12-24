<template>
  <div class="admin-layout">
    <!-- 侧边栏 -->
    <aside class="sidebar">
      <div class="sidebar-logo">
        <div class="logo-icon">A</div>
        <span class="logo-text">Art Design Pro</span>
      </div>

      <nav class="sidebar-menu">
        <ul class="menu-list menu-list--top">
          <li v-for="item in mainMenus" :key="item.label" class="menu-entry">
            <div
              class="menu-item"
              :class="{ active: activeMenu === item.label }"
              @click="handleMenuClick(item)"
            >
              <el-icon><component :is="item.icon" /></el-icon>
              <span class="menu-label">{{ item.label }}</span>
              <el-icon v-if="item.children" class="menu-caret" :class="{ 'menu-caret--open': openMenu === item.label }">
                <ArrowDown />
              </el-icon>
            </div>
            <ul v-if="item.children && openMenu === item.label" class="submenu">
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

        <ul class="menu-list menu-list--secondary">
          <li
            v-for="item in secondaryMenus"
            :key="item.label"
            class="menu-item"
            :class="{ active: activeMenu === item.label }"
            @click="activeMenu = item.label"
          >
            <el-icon><component :is="item.icon" /></el-icon>
            <span class="menu-label">{{ item.label }}</span>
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
          <div class="search-box">
            <el-icon><Search /></el-icon>
            <input v-model="keyword" placeholder="搜索" />
            <kbd>Ctrl K</kbd>
          </div>
          <button class="icon-btn" title="全屏">
            <el-icon><FullScreen /></el-icon>
          </button>
          <button class="icon-btn icon-btn--dot" title="消息">
            <el-icon><Bell /></el-icon>
          </button>
          <button class="icon-btn" title="刷新">
            <el-icon><Refresh /></el-icon>
          </button>
          <button class="icon-btn" title="设置">
            <el-icon><Setting /></el-icon>
          </button>
          <el-avatar :size="32" class="topbar-avatar">A</el-avatar>
        </div>
      </header>

      <div class="content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script>
import {
  Odometer,
  House,
  Trophy,
  EditPen,
  Monitor,
  MagicStick,
  Setting,
  ArrowDown,
  Grid,
  Search,
  FullScreen,
  Bell,
  Refresh,
  User
} from '@element-plus/icons-vue'

const mainMenus = [
  { label: '仪表盘', icon: Odometer, to: '/admin' },
  {
    label: '首页',
    icon: House,
    children: [
      { label: '公告管理', to: '/admin/home/announcements' },
      { label: '比赛管理' }
    ]
  },
  { label: '比赛', icon: Trophy },
  { label: '题目', icon: EditPen }
]

const secondaryMenus = [
  { label: '用户中心', icon: User },
  { label: '判题机', icon: Monitor },
  { label: 'AI配置', icon: MagicStick },
  { label: '系统配置', icon: Setting }
]

export default {
  name: 'AdminLayout',
  components: {
    Odometer,
    House,
    Trophy,
    EditPen,
    Monitor,
    MagicStick,
    Setting,
    ArrowDown,
    Grid,
    Search,
    FullScreen,
    Bell,
    Refresh,
    User
  },
  data() {
    return {
      keyword: '',
      activeMenu: '仪表盘',
      openMenu: '首页'
    }
  },
  computed: {
    pageTitle() {
      return this.$route.meta.title || '仪表盘'
    }
  },
  watch: {
    // 根据当前路由同步高亮菜单
    '$route.path': {
      handler(path) {
        const flat = mainMenus.flatMap((item) => (item.children ? item.children : [item]))
        // 取匹配到的最长路径，避免 /admin 抢走 /admin/home/announcements 的高亮
        const matched = flat
          .filter((item) => item.to && (path === item.to || path.startsWith(item.to + '/')))
          .sort((a, b) => b.to.length - a.to.length)[0]
        if (matched) {
          this.activeMenu = matched.label
          this.openMenu = '首页'
        }
      },
      immediate: true
    }
  },
  created() {
    // 菜单配置不放进 data，避免图标组件被响应式代理
    this.mainMenus = mainMenus
    this.secondaryMenus = secondaryMenus
  },
  methods: {
    handleMenuClick(item) {
      if (item.children) {
        this.openMenu = this.openMenu === item.label ? null : item.label
        return
      }
      this.activeMenu = item.label
      if (item.to) this.$router.push(item.to)
    },
    handleChildClick(child) {
      this.activeMenu = child.label
      if (child.to) this.$router.push(child.to)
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
  height: 64px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 20px;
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
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 0.2px;
}

.sidebar-menu {
  padding: 4px 12px 24px;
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
  margin-top: 18px;
}

.menu-list--secondary {
  margin-top: 4px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 46px;
  padding: 0 12px;
  border-radius: 8px;
  font-size: 17px;
  color: #4b5563;
  cursor: pointer;
  transition: background-color 0.2s, color 0.2s;
}

.menu-item:hover {
  background-color: #f5f7fb;
  color: #1f2430;
}

.menu-item.active {
  background-color: #eef2ff;
  color: #4f7cff;
  font-weight: 500;
}

.menu-label {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.menu-entry {
  list-style: none;
}

.menu-caret {
  font-size: 12px;
  color: #9aa1ac;
  transition: transform 0.2s;
}

.menu-caret--open {
  transform: rotate(180deg);
}

/* 首页下拉列表 */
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
  height: 40px;
  padding: 0 12px 0 36px;
  border-radius: 8px;
  font-size: 16px;
  color: #6b7280;
  background: transparent;
  cursor: pointer;
  transition: color 0.2s;
}

.submenu-item:hover {
  color: #1f2430;
}

.submenu-item.active {
  color: #4f7cff;
  font-weight: 500;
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

.search-box {
  display: flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0 8px 0 10px;
  border-radius: 8px;
  background-color: #f5f7fa;
  color: #9aa1ac;
  margin-right: 4px;
}

.search-box input {
  width: 100px;
  border: none;
  outline: none;
  background: transparent;
  font-size: 13px;
  color: #1f2430;
}

.search-box kbd {
  font-family: inherit;
  font-size: 11px;
  color: #9aa1ac;
  border: 1px solid #e5e7eb;
  border-radius: 4px;
  padding: 1px 4px;
  background-color: #fff;
}

.icon-btn {
  position: relative;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: 8px;
  background: transparent;
  color: #4b5563;
  cursor: pointer;
  font-size: 16px;
}

.icon-btn:hover {
  background-color: #f5f7fa;
}

.icon-btn--dot::after {
  content: '';
  position: absolute;
  top: 6px;
  right: 7px;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background-color: #ef4444;
}

.topbar-avatar {
  margin-left: 6px;
  background-color: #4f7cff;
  font-size: 13px;
}

/* ---------------- 内容区 ---------------- */
.content {
  flex: 1;
  overflow-y: auto;
  padding: 18px 20px 24px;
}

@media (max-width: 640px) {
  .sidebar {
    display: none;
  }

  .search-box {
    display: none;
  }
}
</style>
