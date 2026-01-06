# 前端项目设置指南

## 当前状态

✅ 后端服务已运行在 `http://localhost:5001`
✅ 已创建临时测试前端页面（可访问 `http://localhost:5001` 查看）

## 获取完整前端代码

### 方法1: 从GitHub克隆（推荐）

```bash
git clone https://github.com/mouday/domain-admin-web.git
cd domain-admin-web
```

### 方法2: 从Gitee克隆（国内用户）

```bash
git clone https://gitee.com/mouday/domain-admin-web.git
cd domain-admin-web
```

### 方法3: 手动下载

1. 访问 https://github.com/mouday/domain-admin-web
2. 点击 "Code" -> "Download ZIP"
3. 解压到本地目录

## 安装和运行

### 1. 安装依赖

```bash
# 使用 npm
npm install

# 或使用 pnpm（推荐，更快）
pnpm install
```

### 2. 配置后端API地址

在项目根目录创建或编辑 `.env` 文件：

```env
VITE_API_BASE_URL=http://localhost:5001
```

或者在 `vite.config.js` 或相关配置文件中设置代理：

```javascript
export default {
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:5001',
        changeOrigin: true
      }
    }
  }
}
```

### 3. 启动开发服务器

```bash
# 使用 npm
npm run dev

# 或使用 pnpm
pnpm dev
```

前端通常会在 `http://localhost:5173` 或类似端口运行。

### 4. 构建生产版本

如果需要将前端构建后放到后端 `public` 目录：

```bash
# 构建
npm run build
# 或
pnpm build

# 将构建后的 dist 目录内容复制到 domain_admin/public/ 目录
```

## 技术栈

- **Node.js** - JavaScript运行时
- **Vite.js** - 构建工具
- **Vue3.js** - 前端框架
- **Vue Router** - 路由管理
- **Pinia** - 状态管理
- **Element Plus** - UI组件库
- **Tailwind CSS** - CSS框架

## 默认账号

- 用户名: `admin`
- 密码: `123456`

## 注意事项

1. 确保后端服务运行在 `http://localhost:5001`
2. 前端需要配置正确的API地址
3. 如果遇到跨域问题，后端已配置CORS，应该可以正常访问
4. 开发模式下，前端和后端可以运行在不同端口

## 问题排查

### 无法连接后端API

- 检查后端是否正常运行
- 检查API地址配置是否正确
- 检查浏览器控制台是否有错误信息

### 网络连接问题

如果无法从GitHub/Gitee克隆，可以：
1. 使用VPN或代理
2. 使用镜像站点
3. 手动下载ZIP文件

## 更多信息

- 前端项目地址: https://github.com/mouday/domain-admin-web
- 后端项目地址: https://github.com/mouday/domain-admin
- 文档: https://domain-admin.readthedocs.io/

