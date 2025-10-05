# 交互式商品共购关系分析平台

## 一、项目简介

本项目基于 D3.js 构建“交互式商品共购关系网络图”，将 Amazon 商品共购关系通过力导向网络图可视化。拖动节点可以直观看到产品之间的购买关系，并展示产品关联详情。力导向布局使高相关商品自然聚簇、桥梁商品清晰可见，辅以拖拽-高亮-筛选等交互。

网络图的含义如下：

- 节点 = 商品
- 边 = 被共同购买（如果产品 i 经常与产品 j 共同购买，则该图包含从 i 到 j 的有向边）
- 节点颜色 = 商品分组（共 4 组，分别为 book、dvd、video、music）
- 交互 = 搜索、高亮、固定、缩放、筛选，显示详细信息

## 二、数据集

数据来源于 SNAP 数据集，采用 Amazon 商品共购数据。由于数据集过大（`amazon0302.txt` 约 16,840 KB，`amazon-meta.txt` 约 954,597 KB），超过 GitHub 单文件 100 MB 上限，压缩后仍超限，因此需自行下载到本地：

- https://snap.stanford.edu/data/amazon0302.html
- https://snap.stanford.edu/data/amazon-meta.html

两个数据文件的内容如下：

- `amazon-meta.txt` → 节点信息（id / title / group）。通过抓取亚马逊网站收集，包含 548,552 种不同产品的元数据，收集于 2006 年。
- `amazon0302.txt` → 边信息（source / target）。通过爬取亚马逊网站收集，总节点数 262,111，收集于 2003 年。

## 三、数据预处理（data_preprocessing）

原数据集为 `amazon0302.txt`（记录商品共购关系）和 `amazon-meta.txt`（记录商品元数据）。

使用 `txt_to_json.py` 将原始数据集转化为 D3.js 模板适用的 `amazon.json` 文件，其中：

- `nodes.id` 取自 amazon-meta 的 “Id: title”
- `nodes.group` 取自 amazon-meta 的 group
- `links.source` 和 `links.target` 取自 amazon0302.txt 的共购关系

节点数可自行设置，由于数据集较大，本次选择 100 个节点进行展示。

## 四、数据可视化（data_visualization）

可视化基于 D3 力导向图组件（Force-directed graph component）实现，交互逻辑主要在 `amazon_index.js` 中。

### 运行使用

打开 `data_visualization/index.html`，选择相应的 Web 浏览器进行预览。

如需通过本地 Web 服务器运行，可在该目录下执行：

```sh
npx http-server
```

或使用 [Observable Runtime](https://github.com/observablehq/runtime) 将模块直接导入你的应用。npm 安装：

```sh
npm install @observablehq/runtime@5
npm install https://api.observablehq.com/@d3/force-directed-graph-component@340.tgz?v=3
```

导入 notebook 与 runtime：

```js
import {Runtime, Inspector} from "@observablehq/runtime";
import define from "@d3/force-directed-graph-component";
```

打印名为 “foo” 的单元格的值：

```js
const runtime = new Runtime();
const main = runtime.module(define);
main.value("foo").then(value => console.log(value));
```

## 五、交互功能

1. **整体页面展示**：完整呈现商品共购关系网络图。
2. **鼠标悬停**：悬停节点上方显示商品名，右侧显示商品关联详情。
3. **节点交互**：拖动节点可选择合适位置进行固定；长按鼠标左键显示与该节点共同购买的关联节点；双击取消节点固定状态；拖动或点击时高亮着色显示此节点与关联节点及边，其他节点与边颜色淡化。
4. **查询功能**：在搜索框输入关键字可自动匹配相关商品，选择目标商品后显示其共购关系网络（节点和边高亮），右侧商品关联详情同步更新，不需要时可点击“清除高亮”。
5. **缩放功能**：在视图上支持放大、缩小、重置。
