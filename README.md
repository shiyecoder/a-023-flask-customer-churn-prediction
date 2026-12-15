# 基于Flask+Vue的车企客户流失预测系统的设计与实现

**项目编号** `A-023`  
**技术栈** Flask / Vue

需要源码、SQL 或配套资料，请通过[领取说明](https://github.com/shiyecoder/project-showcase/blob/main/GET-PROJECT.md)里的微信或抖音联系，发送「领取项目 A-023，基于Flask+Vue的车企客户流失预测系统的设计与实现」。具体材料以回复为准。

## 项目简介

1. 构建面向不均衡数据的多分类集成算法与深度神经网络预测模型，实现客户流失行为的精准预测

汽车行业市场竞争日趋激烈，传统人工分析与基础统计方法已难以满足车企精准识别流失风险、优化服务效率的核心需求。本系统基于 Python 前后端分离架构，构建一套集 流失预测、数据分析、风险可视化、精准营销推荐 于一体的车企客户流失预测与管理平台。

实现风险等级直观展示及个性化营销方案辅助推荐。

采用前后端分离架构（Python 后端 + Vue.js 前端），降低架构耦合度。

#### 适用角色

- **管理员**　拥有全部权限，包括用户管理、数据管理、模型管理等。
- **普通用户**　数据查看、流失预测、可视化分析等基本操作权限。
- **表格列**　角色名称、角色标识、描述、状态。
- **操作按钮**　新增角色、编辑角色、删除角色、分配菜单。
- **分配菜单弹窗**　树形复选框，展示完整菜单树，已分配的菜单自动勾选。
- 内置角色（管理员/普通用户）不可删除。

#### 核心功能

- **功能列表**　用户列表展示（分页）。新增用户。编辑用户。删除/禁用用户。角色分配（管理员/普通用户）。

- **处理逻辑**　文件格式校验。解析表头与行数。存储到数据库。

- **处理内容**　缺失值检测与处理。重复值去除。分类字段编码（Label Encoding / One-Hot）。积分使用状态数值提取。数值字段标准化/归一化。流失标签构建（高/中/低风险）。SMOTE 过采样处理不均衡数据。

- **展示内容**　客户总数。各流失风险等级数量及占比。平均满意度。平均年均消费金额。投诉率。

- **图表内容**　车辆类别分布（饼图）。动力类型分布（饼图）。购车渠道分布（柱状图）。配置等级分布（柱状图）。车龄分布（柱状图）。

- **图表内容**　年均消费金额分布（直方图）。距今最后消费天数分布（直方图）。到店频率分布（柱状图）。增值服务购买率（饼图）。

- **图表内容**　满意度评分分布（柱状图）。投诉类型分布（饼图）。不同满意度下的流失风险占比（堆叠柱状图）。有无投诉 vs 流失风险（分组柱状图）。

- **模型列表**　多分类集成算法：随机森林、XGBoost、LightGBM、Gradient Boosting。

- **评估指标**　准确率(Accuracy)、精确率(Precision)、召回率(Recall)、F1-Score、AUC-ROC。

- **展示内容**　模型性能对比表格。模型性能对比柱状图。ROC 曲线对比。最优模型推荐。

- **展示内容**　高风险客户表格（分页），标注关键流失特征（满意度低、长期未消费、有投诉等）。

- **展示内容**　登录日志列表（分页），包含用户名、登录时间、IP地址。

**M8.2 操作日志**

- **功能描述**　记录系统关键操作（数据上传、模型训练、预测操作等）。
- **展示内容**　操作日志列表（分页），包含操作用户、操作类型、操作时间。

#### 业务流程与规则

**预测流程**

加载模型文件（含编码器和标准化器）。对用户输入的特征进行与训练一致的编码和标准化处理。保存预测记录到predictions表。

管理员在角色管理页面点击"分配菜单"，选择菜单项后提交，系统先删除该角色的所有旧菜单关联，再批量插入新的菜单关联，实现权限的更新。权限变更后，用户下次登录时自动应用新权限。

## 界面截图

[![项目界面 1](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/01.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/01.jpg)
[![项目界面 2](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/02.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/02.jpg)

[![项目界面 3](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/03.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/03.jpg)
[![项目界面 4](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/04.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/04.jpg)

[![项目界面 5](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/05.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/05.jpg)
[![项目界面 6](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/06.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/06.jpg)

[![项目界面 7](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/07.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/07.jpg)
[![项目界面 8](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/08.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/08.jpg)

[![项目界面 9](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/09.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/09.jpg)
[![项目界面 10](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/10.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-023/10.jpg)

[返回项目总目录](https://github.com/shiyecoder/project-showcase)
