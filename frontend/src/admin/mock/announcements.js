/**
 * 公告管理前端测试数据
 * 后端接口未就绪时，公告管理页会自动回退到这份数据，支持本地增删改与可见切换
 */

const sampleContent1 = `
<h2>2025 冬季程序设计大赛报名开启</h2>
<p><strong>报名时间：</strong>12 月 1 日 — 12 月 20 日，比赛采用 ACM 赛制，三人一队。</p>
<ul>
  <li>报名入口：比赛列表 →「冬季程序设计大赛」</li>
  <li>比赛时长：5 小时，共 8 道题目</li>
  <li>支持语言：C、C++、Java、Python、Go</li>
</ul>
<p>比赛前请提前完成<span style="color:hsl(207, 90%, 54%);">编译器自测</span>，确认提交环境正常。</p>
<table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse; width: 100%;">
  <thead>
    <tr><th>奖项</th><th>名额</th><th>奖励</th></tr>
  </thead>
  <tbody>
    <tr><td>一等奖</td><td>2 队</td><td>机械键盘 + 荣誉证书</td></tr>
    <tr><td>二等奖</td><td>5 队</td><td>定制鼠标垫 + 荣誉证书</td></tr>
    <tr><td>三等奖</td><td>10 队</td><td>精美笔记本</td></tr>
  </tbody>
</table>
<p>如有疑问请在比赛交流群中反馈。</p>
`

const sampleContent2 = `
<h2>判题系统升级公告</h2>
<p>本次升级主要包含以下内容：</p>
<ol>
  <li>评测机数量由 4 台扩充到 8 台，排队时间明显缩短；</li>
  <li>新增对 <code>C++20</code> 与 <code>Python 3.12</code> 的支持；</li>
  <li>修复部分题目的时间限制误判问题。</li>
</ol>
<blockquote>升级期间（12 月 10 日 02:00 — 04:00）可能出现短暂无法提交的情况，敬请谅解。</blockquote>
<p>如果发现评测结果异常，请附带提交记录 ID 联系管理员。</p>
`

const sampleContent3 = `
<h2>题目规范与题解投稿说明</h2>
<p>为了保持题库质量，所有公开题目需要满足以下要求：</p>
<ul>
  <li>题意清晰，输入输出格式与样例一致；</li>
  <li>必须提供严谨的数据范围说明；</li>
  <li>建议附带 1—2 组容易踩坑的补充样例。</li>
</ul>
<p><strong>题解投稿：</strong>请在对应题目页面的「题解」区域提交，禁止直接给出完整可提交代码之外的猜数据套路。</p>
<p>通过审核的题解会展示在题目详情页中，并记录贡献者。</p>
`

const sampleContent4 = `
<h2>关于账号安全的重要提醒</h2>
<p>近期发现部分账号存在<span style="color:hsl(4, 90%, 58%);">弱密码</span>风险，请及时修改为包含字母、数字与符号的组合密码。</p>
<ul>
  <li>不要在多个平台使用同一密码；</li>
  <li>不要将账号借给他人使用；</li>
  <li>发现异常登录请立即联系管理员冻结账号。</li>
</ul>
<p>平台不会以任何形式向用户索要密码。</p>
`

const sampleContent5 = `
<h2>首页改版说明</h2>
<p>首页已调整为「公告 + 热门题目 + 最新比赛」的结构，公告支持富文本排版，可以插入表格、图片与代码块。</p>
<pre><code class="language-cpp">#include &lt;iostream&gt;
int main() {
    std::cout &lt;&lt; "Hello OKOJ" &lt;&lt; std::endl;
    return 0;
}</code></pre>
<p>如果对排版有建议，欢迎在反馈区留言。</p>
`

const sampleContent6 = `
<h2>维护通知（历史公告）</h2>
<p>平台已于 11 月 1 日完成数据库迁移，历史公告保留归档，不再在首页展示。</p>
<p>本条目用于测试「不可见」状态下的列表展示效果。</p>
`

const minutesAgo = (minutes) => new Date(Date.now() - minutes * 60 * 1000).toISOString()

const rawAnnouncements = [
  {
    id: 6,
    title: '2025 冬季程序设计大赛报名开启',
    content: sampleContent1,
    create_time: minutesAgo(30),
    last_update_time: minutesAgo(10),
    visible: true,
    created_by: { username: 'admin' }
  },
  {
    id: 5,
    title: '判题系统升级公告',
    content: sampleContent2,
    create_time: minutesAgo(60 * 6),
    last_update_time: minutesAgo(60 * 5),
    visible: true,
    created_by: { username: 'root' }
  },
  {
    id: 4,
    title: '题目规范与题解投稿说明',
    content: sampleContent3,
    create_time: minutesAgo(60 * 26),
    last_update_time: minutesAgo(60 * 24),
    visible: true,
    created_by: { username: 'admin' }
  },
  {
    id: 3,
    title: '关于账号安全的重要提醒',
    content: sampleContent4,
    create_time: minutesAgo(60 * 50),
    last_update_time: minutesAgo(60 * 49),
    visible: false,
    created_by: { username: 'security' }
  },
  {
    id: 2,
    title: '首页改版说明',
    content: sampleContent5,
    create_time: minutesAgo(60 * 72),
    last_update_time: minutesAgo(60 * 70),
    visible: true,
    created_by: { username: 'admin' }
  },
  {
    id: 1,
    title: '维护通知（历史公告）',
    content: sampleContent6,
    create_time: minutesAgo(60 * 24 * 20),
    last_update_time: minutesAgo(60 * 24 * 20),
    visible: false,
    created_by: { username: 'root' }
  }
]

// 每次调用返回一份独立副本，避免页面里的本地修改影响下次进入
export function createMockAnnouncements() {
  return rawAnnouncements.map((item) => ({
    ...item,
    created_by: { ...item.created_by }
  }))
}
