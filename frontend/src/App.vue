<template>
  <div id="app" style="background-color: #eee;">
    <router-view></router-view>
  </div>
</template>


<script>

export default {
  name: 'App',
  
}
</script>

<style lang="less">
/* 全局分页样式：与前台题目列表页（/problems）保持一致 */
.el-pagination {
  .btn-prev,
  .btn-next,
  .el-pager li {
    min-width: 32px;
    height: 32px;
    line-height: 32px;
    font-size: 12px;
    background-color: #fff;

    &.is-active {
      background-color: #2d8cf0 !important;
      color: #fff;
    }
  }

  .el-pager li:hover {
    color: #2d8cf0;
  }
}
</style>

